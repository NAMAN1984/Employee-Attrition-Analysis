-- Run once after 01_schema.sql. SQL*Loader imports the generated CSV here.
CREATE TABLE employee_attrition_stage (
    employee_number NUMBER(8), attrition VARCHAR2(3), department VARCHAR2(80),
    gender VARCHAR2(20), monthly_income NUMBER(10,2), years_at_company NUMBER(4),
    salary_band VARCHAR2(20), tenure_band VARCHAR2(30)
);
