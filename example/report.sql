-- Retrieve a runbook for a recorded symptom.
SELECT symptom,runbook
FROM observations
WHERE symptom = 'timeout'
ORDER BY symptom;
