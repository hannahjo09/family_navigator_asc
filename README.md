Data Dictionary Quick Reference Guide:

| Standard Column Name | Description | Value Descriptions| Type |
| --- | --- | --- | --- |
| unique_id | Unique ID | Int64 |
| catchment_area_number | # babies in catchment area (DNP NBHS) | Value Descriptions| Int64 |
| child_dob | Child date of Birth | Value Descriptions| datetime64 |
| final_ip_screen_date | Date of final inpatient screening | Value Descriptions| datetime64 |
| final_op_screen_date | Date of final outpatient screening | Value Descriptions| datetime64 |
| final_ip_nbhs_result | Final inpatient NBHS result (Pass/DNP) | Value Descriptions| Int64 |
| final_op_nbhs_result | Final outpatient NBHS result (Pass/DNP) | Value Descriptions| Int64 |
| dx_initial_date | Date of initial diagnostic assessment | Value Descriptions| datetime64 |
| ei_refer_date | Date of referral to EI/Part C, non-part C | Value Descriptions| datetime64 |
| hearing_aid_tech | Hearing technology Used? | Value Descriptions| Int64 |
| hearing_aid_tech_type | Type of Hearing technology Used? | Value Descriptions| Int64 |
| hearing_aid_date | Date of fitting for first hearing Technology | Value Descriptions| datetime64 |
| ei_pc_enroll_date | Date of enrollment to EI/Part C | Value Descriptions| datetime64 |
| ei_npc_enroll_date | Date of enrollment to EI/ non part C | Value Descriptions| datetime64 |


*For Rendering the dashboard in progress:*
- Be sure to have installed Quarto
- Ensure that 2 files are automatically created as you edit the .qmd: 'report_draft.html', and 'report_draft.quarto_ipynb'. IF NOT -- Contact Hannah, it may be that those need to also be pushed. For now they are not.
- Run 'quarto preview report_draft.qmd' in your terminal, it should pull up a rendering in your browser automatically.
- Leave the terminal and the browser rendering open. Each time you save your code the browser will update to reflect the design changes.
