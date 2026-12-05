SELECT
    count(*) AS "Labelled queries",
    sum(hit) AS "Correct first results",
    sum(returned IS NULL) AS "Queries requiring review"
FROM result;
