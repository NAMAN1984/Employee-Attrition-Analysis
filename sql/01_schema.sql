-- Oracle 12c+; run as the project schema owner.
CREATE TABLE employee_attrition (
    employee_number NUMBER(8) CONSTRAINT pk_employee_attrition PRIMARY KEY,
    attrition        VARCHAR2(3) NOT NULL CHECK (attrition IN ('Yes','No')),
    department       VARCHAR2(80) NOT NULL,
    gender           VARCHAR2(20) NOT NULL,
    monthly_income   NUMBER(10,2) NOT NULL CHECK (monthly_income >= 0),
    years_at_company NUMBER(4) CHECK (years_at_company >= 0),
    salary_band      VARCHAR2(20) NOT NULL,
    tenure_band      VARCHAR2(30)
);

COMMENT ON TABLE employee_attrition IS 'IBM HR Attrition analytical extract; one row per employee';
