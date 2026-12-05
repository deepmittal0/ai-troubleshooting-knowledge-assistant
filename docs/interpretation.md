# Reading the results

An unmatched symptom is sent for review. The interactive retriever returns a source path with every matched answer.

## Metric definitions

- **Labelled queries** uses `count(*)`.
- **Correct first results** uses `sum(hit)`.
- **Queries requiring review** uses `sum(returned IS NULL)`.
