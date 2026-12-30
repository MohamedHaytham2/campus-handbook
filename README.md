# Campus: ask the student handbook a question

A page that answers questions about a university handbook in plain words, shows the answer
it picked, the ones it nearly picked, and nothing at all when it does not know. English by
default, with an العربية switch that swaps both the interface and the answers.

## What it does

* Type a question the way you would ask a person: "what is the fine for an overdue book".
* Returns the matching handbook entry, a match score, and the two or three entries it
  almost chose, so a near miss is visible instead of hidden.
* Says "nothing in the handbook matches that" rather than returning the closest unrelated
  entry when no keyword matches at all.
* Lists the 37 entries it knows, so the boundary of what it can answer is on screen.
* The Arabic switch translates the interface and all 37 answers, and flips the page to RTL.

## How to run

```bash
python app.py            # http://127.0.0.1:8096, standard library only, no installs
python eval.py           # re-scores the 40 questions and rewrites results.json
python -m unittest test_app -q
```

No packages, no model download, no API key. `requirements.txt` says the same thing.

## The handbook and the test set

The 37 entries in `corpus.json` are written for this project: registration, deadlines,
grades, library, labs, exams, fees, clinics, clubs and so on. The 40 questions in `qa.json`
are written separately, one or two per entry, in the wording a student would actually use.

The retriever is BM25 over title, body and tags, with a light suffix trim so "books" hits
"book". Nothing is trained on the test questions.

## Measured result (40 questions)

| | Value |
| --- | --- |
| Right entry first | 35 of 40 (87.5%) |
| Right entry in the top three | 37 of 40 (92.5%) |
| Questions with no match at all | 2 |

The misses are vocabulary, not ranking. "What happens if I plagiarise" gets no match
because the entry says "plagiarism" and the question says "plagiarise". "Is there someone I
can talk to about stress" gets no match because the entry never uses the word "stress". The
third miss, "can I take a term off", lands on the exam rules instead of leave of absence.
All three are in `results.json` with what was returned.

## Limitations

* Keyword matching, not meaning. A question phrased with words the entry never uses will
  miss, and that is the majority of the remaining error.
* One handbook, written for this project. It is not a real university's regulations and
  should not be used as one.
* The Arabic answers are translations of the same 37 entries; they are not a second corpus,
  and a question asked in Arabic words will not match, because the index is English.
* 2 of 40 questions return nothing. That is deliberate: it is better than a confident wrong
  answer, but it is still a failure to answer.

## In plain language

The page is a search over a small handbook. It breaks your question into words, throws away
the common ones, trims plurals, and scores every entry by how often and how rarely those
words appear in it. The highest score wins; the runner-ups are shown so you can see how
close the call was.

On forty questions written separately from the handbook, it picks the right entry first
time thirty-five times, and puts the right entry in the top three thirty-seven times. The
three misses are all the same failure: the question used a word the entry never used. That
is the honest limit of this approach, and the page would rather say nothing than invent an
answer.

## Files

```
app.py            the page, the API, standard library only
retrieve.py       the tokeniser and the BM25 scorer
eval.py           scores the 40 questions and writes results.json
test_app.py       seven checks: stemming, stop words, a known question, no-match, shares
corpus.json       37 handbook entries, English
corpus_ar.json    the same 37 in Arabic
qa.json           40 test questions with the entry each should hit
static/           index.html, app.js, style.css
fonts/            Almarai, Regular and Bold, SIL Open Font License
results.json      the measured numbers and every miss
```

## Licence

Code MIT. Font: Almarai, SIL OFL 1.1.
