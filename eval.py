"""Score the retriever on forty hand-written questions and write results.json."""
import json
from pathlib import Path

from retrieve import Handbook

ROOT = Path(__file__).resolve().parent


def main():
    hb = Handbook()
    qa = json.loads((ROOT / "qa.json").read_text(encoding="utf-8"))
    top1 = top3 = 0
    misses = []
    for row in qa:
        hits = hb.search(row["q"], k=3)
        ids = [h["id"] for h in hits]
        if ids[:1] == [row["answer"]]:
            top1 += 1
        if row["answer"] in ids:
            top3 += 1
        else:
            misses.append({"q": row["q"], "want": row["answer"], "got": ids[0] if ids else None})
    results = {
        "entries": len(hb.entries),
        "questions": len(qa),
        "top1": top1,
        "top1_pct": round(100 * top1 / len(qa), 1),
        "top3": top3,
        "top3_pct": round(100 * top3 / len(qa), 1),
        "misses": misses,
    }
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in results.items() if k != "misses"}, indent=2))
    for m in misses:
        print("MISS", m["q"], "want", m["want"], "got", m["got"])


if __name__ == "__main__":
    main()
