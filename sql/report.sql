SELECT symptom,expected,returned,citation,coalesce(expected=returned,0) AS hit
FROM observations
ORDER BY symptom;
