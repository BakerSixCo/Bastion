"""Filter and rerank one passage list shared by display and answer context."""
from dataclasses import replace
from math import isfinite
import re

from ranking import key_terms, word_tokens

MEDICAL_INTENT = re.compile(r"\b(?:first aid|symptoms?|injur(?:ed|y|ies)|splint(?:s|ing)?|cpr|fracture\w*)\b", re.I)
DEVICE = re.compile(r"\b(?:iphone|ipad|android|laptop|phone|computer|espresso|[a-z]+maker|"
                    r"refrigerator|game console|controller|solder\w*|repair|device|battery|"
                    r"circuit|motherboard|sim card|screen replacement)\b", re.I)
REPAIR_ZIM = re.compile(r"^ifixit(?:_|[.-])", re.I)


def passage_title(passage):
    return passage.title.split(": ", 1)[-1] if passage.zim_path else passage.title


def protected_wrong_sense(question, passage, matcher):
    """Reject an unmatched anchored medical phrase dominating the source title."""
    title = passage_title(passage)
    assessment = matcher.assess(question, title)
    if assessment["decision"] == "wrong_branch":
        return True
    question_words = set(word_tokens(question.casefold()))
    subject = set(key_terms(question))
    for hit in assessment["passage_fields"][0]:
        phrase = set(word_tokens(hit["text"].casefold()))
        if len(phrase) < 2 or phrase <= question_words:
            continue
        if subject.intersection(key_terms(hit["text"])):
            return True
    return False


def rank_passages(question, candidates, scorer=None, *, threshold=None, matcher=None,
                  source_scope=False, phrase_scope=False, limit=5):
    medical = bool(MEDICAL_INTENT.search(question)) or (matcher is not None and bool(matcher.mentions(question)))
    retained = [p for p in candidates if p.tier.used_for_answers]
    if source_scope and medical and not DEVICE.search(question):
        retained = [p for p in retained if not REPAIR_ZIM.match(p.file)]
    if phrase_scope and matcher is not None and medical:
        retained = [p for p in retained if not protected_wrong_sense(question, p, matcher)]
    if scorer is None:
        if threshold is not None:
            raise ValueError("A score threshold requires a semantic scorer")
        return [replace(p, index=i) for i, p in enumerate(retained[:limit], 1)]
    scores = scorer.score(question, retained)
    ranked = sorted(zip(retained, scores, strict=True), key=lambda pair: -pair[1])
    selected = [(p, score) for p, score in ranked
                if isfinite(score) and (threshold is None or score >= threshold)][:limit]
    return [replace(p, index=i, score=score) for i, (p, score) in enumerate(selected, 1)]


class ContextRetriever:
    """Use the same semantic policy at every caller of retrieval."""
    def __init__(self, retriever, scorer, *, threshold, matcher=None,
                 source_scope=True, phrase_scope=True, candidate_limit=30):
        if not 20 <= candidate_limit <= 30:
            raise ValueError("Context reranking uses 20 to 30 passages")
        self.retriever = retriever
        self.scorer = scorer
        self.threshold = threshold
        self.matcher = matcher
        self.source_scope = source_scope
        self.phrase_scope = phrase_scope
        self.candidate_limit = candidate_limit

    def retrieve(self, question, k=5, *, scope="ask", context=None):
        candidates = self.retriever.retrieve(question, self.candidate_limit, scope=scope,
                                             context=context, wide=self.candidate_limit)
        query = f"{context}\n{question}" if context else question
        return rank_passages(query, candidates, self.scorer, threshold=self.threshold,
                             matcher=self.matcher, source_scope=self.source_scope,
                             phrase_scope=self.phrase_scope, limit=k)
