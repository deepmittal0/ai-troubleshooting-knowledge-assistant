# Input dictionary

All rows are synthetic. Each CSV row represents one observation. Empty CSV fields are SQL NULL.

| Field | SQLite definition | Example |
|---|---|---|
| `symptom` | TEXT NOT NULL | gateway timeout |
| `expected` | TEXT NOT NULL | KB-01 |
| `returned` | TEXT | KB-01 |
| `citation` | TEXT | kb/timeouts.md |
