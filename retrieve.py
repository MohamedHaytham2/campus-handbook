"""A small keyword retriever over the campus handbook, pure standard library.

Scoring is BM25 over title, body and tags, with a light suffix trim so that
"books" matches "book" and "deadlines" matches "deadline". No model download,
no service, no key.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
K1, B = 1.4, 0.72
STOP = set("""a an and are as at be by can do does for from get got has have how i if in
is it its me my of on or the there to was what when where which who why will with you
your""".split())


def words(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP:
            continue
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 4 and w.endswith(("ses", "xes", "ches", "shes")):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


class Handbook:
    def __init__(self, path: Path | None = None):
        self.entries = json.loads((path or ROOT / "corpus.json").read_text(encoding="utf-8"))
        self.docs = []
        for e in self.entries:
            self.docs.append(words(e["title"]) * 3 + words(e["text"]) + words(" ".join(e["tags"])) * 2)
        self.n = len(self.docs)
        self.avg = sum(len(d) for d in self.docs) / max(1, self.n)
        self.df: dict[str, int] = {}
        for d in self.docs:
            for w in set(d):
                self.df[w] = self.df.get(w, 0) + 1

    def idf(self, w: str) -> float:
        df = self.df.get(w, 0)
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def search(self, query: str, k: int = 4) -> list[dict]:
        q = words(query)
        if not q:
            return []
        scored = []
        for i, doc in enumerate(self.docs):
            score = 0.0
            length = len(doc)
            for w in q:
                tf = doc.count(w)
                if not tf:
                    continue
                denom = tf + K1 * (1 - B + B * length / self.avg)
                score += self.idf(w) * tf * (K1 + 1) / denom
            if score > 0:
                scored.append((score, i))
        scored.sort(reverse=True)
        if not scored:
            return []
        top = scored[0][0]
        out = []
        for score, i in scored[:k]:
            e = self.entries[i]
            out.append({
                "id": e["id"], "title": e["title"], "text": e["text"],
                "score": round(score, 2), "share": round(score / top, 3),
            })
        return out


if __name__ == "__main__":
    hb = Handbook()
    for q in ("can I bring my phone to the exam", "how much is a transcript"):
        print(q, "->", hb.search(q)[0]["title"])
