"""Build a SQLite vector index and retrieve cited passages without external services."""
import argparse
import collections
import hashlib
import json
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "retrieval.json").read_text())


def vector(text: str) -> list[float]:
    """Map word counts into a fixed-width vector using stable feature hashing."""
    values = [0.0] * CONFIG["dimensions"]
    for token, count in collections.Counter(re.findall(r"[a-z0-9]+", text.lower())).items():
        key = hashlib.sha256(token.encode()).digest()
        values[int.from_bytes(key[:4], "big") % len(values)] += count
    norm = math.sqrt(sum(x*x for x in values)) or 1.0
    return [x/norm for x in values]


def build_index(db: sqlite3.Connection) -> None:
    """Refresh the index atomically from the bundled Markdown documents."""
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS passages (source TEXT, body TEXT, embedding TEXT)")
        db.execute("DELETE FROM passages")
        for path in sorted((ROOT / "kb").glob("*.md")):
            words = path.read_text().split()
            for i in range(0, len(words), CONFIG["chunk_words"]-CONFIG["overlap_words"]):
                body = " ".join(words[i:i+CONFIG["chunk_words"]])
                db.execute("INSERT INTO passages VALUES (?,?,?)",
                           (path.name, body, json.dumps(vector(body))))


def retrieve(db: sqlite3.Connection, query: str) -> tuple[str, str]:
    """Return the closest passage and citation, or abstain below the threshold."""
    needle = vector(query)
    best, answer = CONFIG["min_score"], ("", "No matching passage.")
    for source, body, embedding in db.execute("SELECT * FROM passages ORDER BY source, rowid"):
        score = sum(x*y for x, y in zip(needle, json.loads(embedding)))
        if score > best:
            best, answer = score, (source, body)
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="gateway timeout latency")
    parser.add_argument("--index", default=":memory:")
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.index)) as db:
        build_index(db)
        if args.evaluate:
            from time import perf_counter
            cases = json.loads((ROOT / "kb-eval.json").read_text())
            start = perf_counter()
            correct = sum(retrieve(db, q)[0] == expected for q, expected in cases)
            print(json.dumps({"queries":len(cases), "correct":correct,
                              "hit_at_one":correct/len(cases),
                              "elapsed_ms":round((perf_counter()-start)*1000, 3)}))
        else:
            source, passage = retrieve(db, args.query)
            print(passage, f"[kb/{source}]" if source else "")
