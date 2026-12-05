"""Run the bundled analysis against an isolated, in-memory SQLite database."""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run():
    with sqlite3.connect(":memory:") as database:
        database.executescript((ROOT / "fixture.sql").read_text())
        result = database.execute((ROOT / "report.sql").read_text())
        print(" | ".join(column[0] for column in result.description))
        for row in result:
            print(" | ".join("NULL" if value is None else str(value) for value in row))


if __name__ == "__main__":
    run()
