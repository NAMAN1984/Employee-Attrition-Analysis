OPTIONS (SKIP=1)
LOAD DATA
INFILE 'sql/employee_attrition_load.csv'
INTO TABLE employee_attrition_stage
APPEND
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(
  employee_number INTEGER EXTERNAL,
  attrition CHAR(3),
  department CHAR(80),
  gender CHAR(20),
  monthly_income DECIMAL EXTERNAL,
  years_at_company INTEGER EXTERNAL NULLIF years_at_company=BLANKS,
  salary_band CHAR(20),
  tenure_band CHAR(30)
)
