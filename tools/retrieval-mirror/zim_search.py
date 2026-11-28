"""The article lookup and HTML-to-text path in com.bastion.terminal.kiwix."""
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

from build_index import trim, utf16_length
from ranking import SourceTier, word_tokens


# ZimLibrary.kt:103-106, 414-435. Use only the archives named in the lane's corpus.
KIT_PREFIXES = ("wikipedia_en_medicine_", "wwwnc.cdc.gov_", "nhs.uk_en_medicines_", "irp.fas.org_")
LISTING = re.compile(r"^(questions/tagged|tags|users|search)([/_?]|$)")
TRANSLATION = re.compile(r"/[a-z]{2}(-[a-z]{2,4})?$")
SITE_TRIM = re.compile(r"^(s|es)?( for adults\b| \||:| \()")

DROP_SECTIONS = {
    "references", "external links", "see also", "further reading", "notes",
    "bibliography", "sources", "citations", "footnotes",
}
NAMED = dict(zip(
    "amp lt gt quot apos nbsp ndash mdash hellip deg times minus plusmn micro le ge "
    "rsquo lsquo rdquo ldquo middot".split(),
    ("&", "<", ">", '"', "'", " ", "–", "—", "…", "°", "×", "−", "±", "µ", "≤", "≥",
     "’", "‘", "”", "“", "·"),
))
ENTITY = re.compile(r"&(#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[a-zA-Z]{2,8});", re.ASCII)
TAG = re.compile(r"<[^>]+>")
REDIRECT = re.compile(
    r"""<meta\b[^>]*http-equiv\s*=\s*["']?refresh["']?[^>]*content\s*=\s*["'][^"'>]*?url\s*=\s*['"]?([^"'>]+)""",
    re.I | re.S | re.ASCII,
)


def decode_entities(text):
    # HtmlText.kt:104-122. Only the small named-entity table above is recognized.
    def decode(match):
        entity = match[1]
        if entity.startswith("#"):
            code = int(entity[2:], 16) if entity[1:2].lower() == "x" else int(entity[1:])
            return chr(code) if code <= 0x10FFFF else match[0]
        return NAMED.get(entity, match[0])

    return ENTITY.sub(decode, text)


def extract_html(html):
    # HtmlText.kt:19-52, 82-102. Preserve the regex pass order and skip-level test.
    for pattern in (
        r"<head\b.*?</head>", r"<(script|style|noscript|template)\b.*?</\1>",
        r"<!--.*?-->", r"<(nav|header|footer)\b.*?</\1>",
    ):
        html = re.sub(pattern, " ", html, flags=re.I | re.S | re.ASCII)
    html = re.sub(r'<sup\b[^>]*class="[^"]*reference[^"]*"[^>]*>.*?</sup>', "",
                  html, flags=re.I | re.S | re.ASCII)
    html = re.sub(r"<(figure|figcaption)\b.*?</\1>", " ", html, flags=re.I | re.S | re.ASCII)
    html = re.sub(
        r"<h([1-4])\b[^>]*>(.*?)</h\1>",
        lambda m: "\n\n" + "#" * max(2, int(m[1])) + " " + trim(TAG.sub("", m[2])) + "\n\n",
        html, flags=re.I | re.S | re.ASCII,
    )
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I | re.ASCII)
    html = re.sub(r"<li\b[^>]*>", "\n- ", html, flags=re.I | re.ASCII)
    html = re.sub(r"</(p|div|section|ul|ol|table|tr|blockquote|details|dl)>", "\n\n", html, flags=re.I)
    html = re.sub(r"</(td|th|dd|dt)>", " ", html, flags=re.I)
    text = decode_entities(TAG.sub("", html))
    text = re.sub(r"\[(\d{1,3}|[a-z]|citation needed|clarification needed|when\?|who\?|note \d+)]",
                  "", text, flags=re.I | re.ASCII)
    text = re.sub(r"[ \t\x0B\f\r]+", " ", text.replace("\u00a0", " "))
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\bAsked\s[\s\S]{0,90}?Viewed\s+[\d.,]+[km]?\s+times?", "", text, flags=re.ASCII)
    text = re.sub(r"^(asked|answered|edited) \w{3} \d{1,2} '\d\d at \d{1,2}:\d\d\n[^\n]{0,60}(\n- [\d.,k]+)*$",
                  "", text, flags=re.I | re.M | re.ASCII)
    lines = []
    skip_level = 0
    for line in trim(re.sub(r"\n{3,}", "\n\n", text)).split("\n"):
        heading = re.fullmatch(r"(#{1,6}) (.+)", line)
        if heading:
            level = len(heading[1])
            if 1 <= skip_level <= level:
                skip_level = 0
            if skip_level == 0 and trim(heading[2]).lower() in DROP_SECTIONS:
                skip_level = level
                continue
        if skip_level == 0:
            lines.append(line)
    return trim(re.sub(r"\n{3,}", "\n\n", "\n".join(lines)))


def redirect_target(html):
    # HtmlText.kt:59-80.
    match = REDIRECT.search(html)
    if match is None:
        return None
    target = trim(match[1]).split("#", 1)[0]
    while target.startswith("./"):
        target = target[2:]
    while target.startswith("../"):
        target = target[3:]
    target = unquote(target)
    return target if trim(target) and "://" not in target else None


def native_redirect(entry):
    for _ in range(5):
        if not entry.is_redirect:
            break
        entry = entry.get_redirect_entry()
    return entry


def entry_by_path_or_title(archive, key):
    if archive.has_entry_by_path(key):
        return archive.get_entry_by_path(key)
    if archive.has_entry_by_title(key):
        return archive.get_entry_by_title(key)
    return None


def follow_html_redirect(archive, entry):
    # ZimLibrary.kt:324-341. The article reader may start on a native redirect.
    for _ in range(3):
        current = native_redirect(entry)
        if current.is_redirect:
            return entry
        item = current.get_item()
        if not item.mimetype.startswith("text/html") or item.size > 4096:
            return entry
        target = redirect_target(bytes(item.content).decode("utf-8", errors="replace"))
        if target is None:
            return entry
        base, _, _ = entry.path.rpartition("/")
        for key in (target, f"{base}/{target}" if base else target, target.replace("_", " ")):
            resolved = entry_by_path_or_title(archive, key)
            if resolved is not None:
                entry = native_redirect(resolved)
                break
        else:
            return entry
    return entry


def title_coverage(title, terms):
    words = word_tokens(title.lower())
    return sum(any(word.startswith(term) for word in words) for term in terms)


@dataclass(frozen=True)
class Hit:
    title: str
    path: str
    file: str
    rank: int = 0


@dataclass
class OpenArchive:
    title: str
    archive: object
    searcher: object
    suggestion: object


class ZimLibrary:
    def __init__(self, files=()):
        self.open = {}
        if not files:
            return
        from libzim.reader import Archive
        from libzim.search import Query, Searcher
        from libzim.suggestion import SuggestionSearcher

        self.query = Query
        for path in sorted(map(Path, files), key=lambda p: -p.stat().st_size):
            if not SourceTier.for_zim(path.name).used_for_answers:
                continue
            archive = Archive(path)
            if not archive.has_fulltext_index:
                raise ValueError(f"No full-text index in {path.name}")
            title = archive.get_metadata("Title").decode("utf-8", errors="replace") if "Title" in archive.metadata_keys else ""
            self.open[str(path)] = OpenArchive(title if trim(title) else path.stem, archive,
                                               Searcher(archive), SuggestionSearcher(archive))

    @classmethod
    def kit(cls, root):
        files = []
        for prefix in KIT_PREFIXES:
            matches = sorted(Path(root).glob(prefix + "*.zim"))
            if len(matches) != 1:
                raise ValueError(f"Expected one {prefix}*.zim in {root}, found {len(matches)}")
            files.extend(matches)
        return cls(files)

    def run_search(self, source, file, query, limit):
        # ZimLibrary.kt:343-367. Python libzim SearchResult exposes no Xapian
        # match percentage. Keep the native result offset for loose-hit tie breaks.
        try:
            result = source.searcher.search(self.query().set_query(query)).get_results(0, limit)
            return [Hit(row.title, row.path, file, rank)
                    for rank, row in enumerate(result)
                    if not LISTING.search(row.path) and not TRANSLATION.search(row.path)]
        except RuntimeError:
            return []

    def search(self, terms, limit=5):
        # ZimLibrary.kt:215-242. Vote by path, keep the first hit from each path.
        all_hits = []
        for file, source in self.open.items():
            strict = self.run_search(source, file, " ".join(terms), limit * 4)
            strict.sort(key=lambda hit: -title_coverage(hit.title, terms))
            strict = strict[:limit]
            if len(strict) >= limit or len(terms) < 2:
                all_hits.extend(strict)
                continue
            queries = [[term] for term in terms] if len(terms) == 2 else zip(terms, terms[1:])
            votes = {}
            for query in queries:
                for hit in self.run_search(source, file, " ".join(query), limit):
                    if title_coverage(hit.title, terms):
                        first, count = votes.get(hit.path, (hit, 0))
                        votes[hit.path] = first, count + 1
            loose = [first for first, _ in sorted(votes.values(), key=lambda pair: (-pair[1], pair[0].rank))]
            unique = {}
            for hit in strict + loose:
                unique.setdefault(hit.path, hit)
            all_hits.extend(list(unique.values())[:limit])
        return all_hits

    def site_title(self, source, phrase):
        # ZimLibrary.kt:299-315. Python suggestions expose paths, so read title
        # metadata from the entry before applying the same filter.
        if utf16_length(phrase) < 4:
            return None
        try:
            paths = source.suggestion.suggest(phrase).get_results(0, 25)
            entries = []
            for path in paths:
                try:
                    entry = source.archive.get_entry_by_path(path)
                except (KeyError, RuntimeError):
                    continue
                if (entry.title[:len(phrase)].lower() == phrase.lower()
                        and SITE_TRIM.match(entry.title[len(phrase):])):
                    entries.append(entry)
            entries.sort(key=lambda entry: (
                not entry.title[len(phrase):].lower().startswith(" for adults"), utf16_length(entry.title)))
            return next((entry for entry in entries if not entry.is_redirect
                         and entry.get_item().mimetype.startswith("text/html")), None)
        except (KeyError, RuntimeError):
            return None

    def title_lookup(self, phrases, limit=2):
        # ZimLibrary.kt:251-290. The site-title lookup can add a second distinct
        # entry after the exact match for the same phrase.
        all_hits = []
        for file, source in self.open.items():
            archive = source.archive
            out = {}
            for phrase in phrases:
                if len(out) >= limit:
                    break
                lower = phrase.lower()
                variants = [phrase[:1].upper() + phrase[1:], lower[:1].upper() + lower[1:], phrase.upper()]
                if utf16_length(phrase) > 4 and lower.endswith("s"):
                    variants.append(phrase[:1].upper() + phrase[1:-1])
                for variant in dict.fromkeys(variants):
                    try:
                        if not archive.has_entry_by_title(variant):
                            continue
                        entry = native_redirect(archive.get_entry_by_title(variant))
                        if entry.is_redirect or not entry.get_item().mimetype.startswith("text/html"):
                            continue
                        entry = follow_html_redirect(archive, entry)
                        out.setdefault(entry.path, Hit(entry.title, entry.path, file))
                        break
                    except (KeyError, RuntimeError):
                        continue
                if not any(hit.title.lower().startswith(lower) for hit in out.values()):
                    entry = self.site_title(source, phrase)
                    if entry is not None:
                        out.setdefault(entry.path, Hit(entry.title, entry.path, file))
            all_hits.extend(out.values())
        return all_hits

    @lru_cache(maxsize=24)
    def article(self, file, path):
        # ZimLibrary.kt:369-382. Keep the requested path even after a redirect.
        archive = self.open[file].archive
        try:
            entry = follow_html_redirect(archive, archive.get_entry_by_path(path))
            item = native_redirect(entry).get_item()
            if not item.mimetype.startswith("text/html"):
                return None
            return entry.title, extract_html(bytes(item.content).decode("utf-8", errors="replace"))
        except (KeyError, RuntimeError):
            return None
