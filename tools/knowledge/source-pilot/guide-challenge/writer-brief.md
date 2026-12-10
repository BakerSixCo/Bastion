# guide-challenge-1: writer brief (v3: kinds of topic, for guide-challenge-5 and its calibration)

You are writing test questions for BASTION, an offline phone app for people in the backcountry, off-grid or in an
emergency. The app has a list of guide pages and a search box where people type or speak a few words to find a page.
Your questions test that search. Write naturally: do not try to make the search succeed or fail. Read only the files
named in your task. Do not look at any other file and do not search the web.

Write UTF-8 JSON to the file your task names: one array of objects, with exactly the fields below. When you are done,
reply with counts only (how many objects you wrote to each file), never the questions themselves.

Every object has three wordings of the same need:
- `keyword`: 1 to 3 words, as someone types into a search box (part C: up to 5 words).
- `question`: one full question or request, as typed.
- `spoken`: what the person says aloud to the phone, casually, the way people talk. Write numbers as words.

## Part A: topics (`topics.json`)

For each domain in `domains.json` that your task names, write the number of topics your task gives. A topic is
something a real person might look up on such a phone: a practical need, an emergency, an illness, a how-to, gear or a
skill. Use the domain's subject list for ideas and spread over it. No two topics may be about the same thing.
Be specific: each topic is one particular thing (an illness, injury, creature, plant, hazard, task, piece of gear or
skill), not a broad area such as first aid, navigation or shelter.
Your task lists topics that already exist elsewhere: do not write those, or anything close to them.

Fields: `domain` (the domain's `domain` string, copied exactly), `topic` (a short name), `terms`, `keyword`,
`question`, `spoken`.

`terms`: every word or phrase that names this topic, everyday and technical, singular and plural, in lower case. A
trailing `*` matches any ending (`blister*` matches blister, blisters, blistered). Name the topic only. Leave out
general words such as "how", "treat", "first aid", "make", "signs" or "safe". Each of `keyword`, `question` and
`spoken` must contain at least one of the terms.

When your task names a kind of topic, add the field `kind` with that kind:
- `named`: a topic as above, named in its wordings.
- `sibling`: something right next to the subject of the page your task names from `pages.json` (the same body part,
  cause, creature, place or kind of emergency) that no page in `pages.json` covers. It is named in its wordings, as
  above. Add the field `near` with that page's id, and leave `domain` empty.
- `described`: a topic told without its name, the way a person who does not know the name would say it: what they
  see, feel, hear or face (for example, an illness told by its signs). `terms` still lists every name of the topic,
  but none of `keyword`, `question` and `spoken` may contain any of them.

## Part B: situations (`lay.json`)

For each page your task names from `pages.json` (id, title, topic names), write 3 situations in which someone needs
that page. Write each as a person with no training would, in their own everyday words: how a worried person would type
or say it. Don't copy the page's technical words unless such a person would use them. The 3 situations must differ (a
different person, symptom or moment), not be rewordings of one.

Fields: `page` (the page id), `keyword`, `question`, `spoken`.

## Part C: details (`detail.json`)

For each page your task names from `pages.json`, write 2 questions about the page's main subject with one added detail
that changes what the person needs to know: a population (for example pregnant, elderly, a toddler), a medicine they
take, a condition they have, a symptom, a place, or a piece of gear. Prefer specific details that a short official
page on the subject would probably not mention (a named medicine, a chronic condition, an unusual place or piece of
gear) over common ones (a child, a tent, a hill). The details of one page must differ in kind where possible.

Fields: `page`, `kind` (one of `population`, `medicine`, `condition`, `symptom`, `place`, `gear`), `subjectTerms`
(words naming the page's own specific subject, such as "frostbite" rather than "cold"; avoid words that appear in
many page titles, such as "water", "safe" or "emergency"), `detailTerms` (words naming the detail),
`keyword` (up to 5 words), `question`, `spoken`. Terms are lower case, and `*` is allowed as in part A. Each wording
must contain at least one subject term and at least one detail term.
