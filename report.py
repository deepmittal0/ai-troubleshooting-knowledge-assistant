"""Run the project report on a local CSV fixture using an in-memory database."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def report(source: Path) -> tuple[list[str], list[dict], dict]:
    """Validate the header, load typed observations, then calculate rows and KPIs."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
        columns = [row["name"] for row in db.execute("PRAGMA table_info(observations)")]
        with source.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.reader(stream)
            if next(reader, None) != columns:
                raise ValueError("Expected CSV header: " + ",".join(columns))
            placeholders = ", ".join("?" for _ in columns)
            for line, values in enumerate(reader, 2):
                if len(values) != len(columns):
                    raise ValueError(f"Wrong number of columns on line {line}")
                try:
                    db.execute(
                        f"INSERT INTO observations VALUES ({placeholders})",
                        [value if value != "" else None for value in values],
                    )
                except sqlite3.IntegrityError as exc:
                    raise ValueError(f"Invalid observation on line {line}: {exc}") from exc
        query = (ROOT / "sql/report.sql").read_text(encoding="utf-8").strip().rstrip(";")
        db.execute("CREATE TEMP VIEW result AS " + query)
        cursor = db.execute("SELECT * FROM result")
        fields = [col[0] for col in cursor.description]
        records = [dict(row) for row in cursor]
        metrics = dict(db.execute((ROOT / "sql/kpis.sql").read_text()).fetchone())
        return fields, records, metrics


def main() -> None:
    """Print a JSON report or a CSV table suitable for spreadsheet import."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/observations.csv")
    parser.add_argument("--csv", action="store_true", help="write result rows as CSV")
    args = parser.parse_args()
    try:
        fields, rows, metrics = report(args.input)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.csv:
        import sys

        writer = csv.DictWriter(sys.stdout, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps({"metrics": metrics, "rows": rows}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
