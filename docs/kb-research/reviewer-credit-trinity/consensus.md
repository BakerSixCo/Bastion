# Crediting card reviewers: trinity answer (2026-12-06)

The owner asked: BASTION is a community project, so should reviewers be offered credit (opt-in, with their name)?
Should the credit say which cards they reviewed, or only that they contributed? Should it be gamified with contributor
tiers? Claude sealed its answer first (`answer-claude.md`, f93ed498), then Gemini and GPT answered the same brief
(`brief.txt`, `answer-gemini.md`, `answer-gpt.md`).

| Point | Agree |
|---|---|
| Offer credit: opt-in, asked only after a finished batch, never required to review | 3/3 |
| Collect only the name or pseudonym they want shown; no email, employer or licence number | 3/3 |
| Keep credit records separate from the ratings, so ratings stay pseudonymous | 3/3 |
| One alphabetical contributor list (repository, app About screen, review site), grouped by kind of reviewer | 3/3 |
| A way to withdraw (a private removal code, or contact); removal takes effect at the next release; cached copies may persist | 3/3 |
| Precedent: journals' annual reviewer thank-you lists, the all-contributors spec ("review" role), Zooniverse's optional names | 3/3 |
| **No names on cards.** A name implies endorsement of final text the reviewer never saw, raises liability questions for clinicians, and would also land on the deliberate test cards | 3/3 |
| Per-card record instead: an anonymous review history (how many reviewers, their roles, date, text version, fixes made, re-review after edits), signed by the maintainer, in the validity record | 3/3 |
| No leaderboards, points or rewards for flags, catches, speed or volume. The ratings are measurement data: rewards push people to over-flag and rush (Goodhart's law). Citizen-science volunteers are driven by the mission and by feedback | 3/3 |
| **No tiers at all:** flat, equal credit; one careful batch counts as much as five | 2/3 (Gemini, GPT; Claude had suggested tiers by finished batches only) |
| No role or credential line in the credit: it is self-reported and unverified | 2/3 (Gemini, GPT; Claude had it as an opt-in extra) |
| A shareable link with self-reported roles cannot show that two distinct, qualified clinicians reviewed a medical card. Verify eligibility privately before claiming that standard | 2/3 (GPT explicitly, Gemini noted it; Claude missed it) |

**Verdict: build opt-in, project-level credit**:
- Ask after the first finished batch.
- Collect only the display name the reviewer chooses.
- Store it apart from the ratings, with a removal code.
- Publish one alphabetical list.
- No tiers, no per-card names, no gamification.

**Open issue for the owner (from GPT and Gemini).** On the medical site, the card gate method's "two clinicians per
card" needs reviewers whose qualification is known. With one shared link, that cannot be shown. Standard practice is
how journal editors work: identity and qualification are known privately, and published reviews stay anonymous.

**Owner decision 2026-12-06:** "One shared link and yes opt in". The opt-in credit is built: name only, after a
finished batch, kept apart from the ratings, removal code, `CONTRIBUTORS.md`. The medical site keeps one shared link.
So a medical card's review record must say what was measured: "reviewed by 2 reviewers who said they are clinicians".
It must not say "2 clinicians" until reviewers' qualifications are known.
