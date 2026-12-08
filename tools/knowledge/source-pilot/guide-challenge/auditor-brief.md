# guide-challenge-1: auditor brief

You are checking questions for BASTION, an offline phone guide app. `pages-full.json` lists its guide pages: id,
title, topic names and section headings. `audit-questions.json` lists questions people might type (`qid`,
`question`).

For each question, list the ids of the pages a person asking it would want to open: pages whose subject covers the
question, even partly. Give up to 3, best first. If no page covers the question's subject, give an empty list. A page
that only shares a word with the question but is about something else does not count.

Judge each question on its own. Read only these two files. Do not look at any other file and do not search the web.

Write `audit.json` to the folder your task names: an array of `{"qid": ..., "pages": [...]}`, one entry per question,
in any order. When you are done, reply with counts only: how many questions, and how many have an empty list.
