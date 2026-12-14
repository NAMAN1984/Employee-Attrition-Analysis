-- Run once after SQL*Loader populated employee_attrition_stage.
INSERT INTO employee_attrition (
    employee_number, attrition, department, gender, monthly_income,
    years_at_company, salary_band, tenure_band
)
SELECT employee_number, attrition, department, gender, monthly_income,
       years_at_company, salary_band, tenure_band
FROM employee_attrition_stage
WHERE employee_number IS NOT NULL;

COMMIT;

-- Confirm one loaded record per employee.
SELECT COUNT(*) AS loaded_rows, COUNT(DISTINCT employee_number) AS unique_employees
FROM employee_attrition;
