-- Rates always use leavers / employees in the same group. A one-person group
-- therefore produces a valid 0% or 100% rate; it is never suppressed.
SELECT department,
       COUNT(*) AS employees,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS leavers,
       ROUND(100 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_pct
FROM employee_attrition
GROUP BY department
ORDER BY attrition_pct DESC;

-- NULL tenure stays explicitly visible as Unknown; it is not imputed.
SELECT CASE
         WHEN years_at_company IS NULL THEN 'Unknown'
         WHEN years_at_company <= 1 THEN '0–1 years'
         WHEN years_at_company <= 3 THEN '2–3 years'
         WHEN years_at_company <= 5 THEN '4–5 years'
         WHEN years_at_company <= 10 THEN '6–10 years'
         ELSE '11+ years'
       END AS tenure_band,
       COUNT(*) AS employees,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS leavers,
       ROUND(100 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_pct
FROM employee_attrition
GROUP BY CASE
         WHEN years_at_company IS NULL THEN 'Unknown'
         WHEN years_at_company <= 1 THEN '0–1 years'
         WHEN years_at_company <= 3 THEN '2–3 years'
         WHEN years_at_company <= 5 THEN '4–5 years'
         WHEN years_at_company <= 10 THEN '6–10 years'
         ELSE '11+ years'
       END
ORDER BY MIN(years_at_company) NULLS LAST;

SELECT salary_band, COUNT(*) AS employees,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS leavers,
       ROUND(100 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS attrition_pct
FROM employee_attrition
GROUP BY salary_band
ORDER BY MIN(monthly_income);

-- Manual rate audit: raw counts and independently rounded ratio.
SELECT department, COUNT(*) AS denominator,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS numerator,
       ROUND(SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 6) AS rate_decimal
FROM employee_attrition
GROUP BY department;
