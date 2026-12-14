# Power BI dashboard build

The machine used to prepare this project does not have Power BI Desktop, so a `.pbix` was not created. These are the import-ready fact data, theme, measures, and visual assets to build the report in Power BI Desktop.

1. Open Power BI Desktop and choose **Get data → Text/CSV**. Load `powerbi/employee_attrition.csv`. Confirm `EmployeeNumber` is whole number, `MonthlyIncome` decimal/currency, and `AttritionFlag` whole number. Name the table `employee_attrition`.
2. Import `powerbi/theme.json` using **View → Themes → Browse for themes**.
3. Add each measure in `measures.dax` to the model. Format **Attrition Rate** as Percentage with one decimal place.
4. Use a 16:9 canvas with a deep navy page background. Add a title and a subtitle stating this is descriptive analysis of the IBM sample.
5. Add four KPI cards: **Employees**, **Leavers**, **Attrition Rate**, and **Average Monthly Income**.
6. Add a horizontal bar chart: Department on Y axis, Attrition Rate on X axis, Employees as tooltip. Add a column chart for TenureBand and one for SalaryBand, both using Attrition Rate and Employees in tooltips. Sort TenureBand by the numeric tenure order 1–5 if Power BI does not retain the CSV category order.
   In Data view, select `TenureBand` → **Column tools → Sort by column → TenureOrder**. Select `SalaryBand` and sort it by `SalaryOrder`.
7. Add slicers for Department and Gender. Set slicers to affect all charts and cards. Add a detail table with Department, Gender, TenureBand, SalaryBand, Employees, and Leavers if space allows.
8. Save as `Employee_Attrition_Analysis.pbix` in this folder after building it in Power BI Desktop.

The ready-made dark charts in `assets/` are Python-generated evidence visuals; they are not Power BI report screenshots.
