# Technical skill mentions and advertised salaries

This AEM 5840 project examines how advertised salary ranges differ between postings that mention technical skills and those without a detected mention. It compares all sampled roles and then repeats the comparison within technical/data roles and other roles.

## Reproduce the analysis

The November 3, 2026 snapshot contains 4,446 postings from 22 Ashby and Greenhouse employer boards. Run these commands from the repository root.

```bash
python -m pip install -r requirements.txt
python analyze_full_job_market.py --input jobs_full_descriptions.csv.gz --output analyzed_jobs
python compare_salaries.py
```

The raw snapshot and the full enriched table use gzip compression. pandas reads both directly. Rerunning the first script also produces an uncompressed enriched CSV.

## Read the results

The analysis identified 1,982 postings with candidate annual salary ranges. Of those, 1,682 also matched the U.S. location rules. Salary is the midpoint of each posting's advertised range in dollars per year. The table shows the median of those midpoints.

| Role group | Skill detected | No skill detected | Difference |
| --- | ---: | ---: | ---: |
| All roles | $260,000 (715) | $223,050 (967) | $36,950 |
| Technical/data | $276,000 (491) | $274,500 (212) | $1,500 |
| Other | $218,200 (224) | $209,500 (755) | $8,700 |

Technical/data roles account for 491 of the 715 postings with a skill match and 212 of the 967 without one. This difference in role mix may explain part of the overall salary gap. The employer sample and automated labels limit the conclusions to descriptive associations.

See `analyzed_jobs/salary_comparison.csv` for means, medians and counts. The detailed comparison distinguishes requirement, preference and other keyword matches. The board coverage table reports how many postings from each board enter the analysis.

## Validate the labels

Open `analyzed_jobs/manual_validation_sample.csv`. Compare the location, job description and salary evidence with the automated labels. Record judgments in `manual_us_location`, `manual_salary_valid`, `manual_skill_label` and `review_notes`. Check base pay, location-specific ranges and skill terms used only in employer or product descriptions. The scripts do not yet incorporate manual decisions.

## AEM 5840 requirements and current status

The course Project Instructions (steps 2 and 3, AI tools policy) set a 50% ceiling on code sourced from generative AI. Each AI-assisted line needs a citation. The first line of each task uses `#AI- Used ChatGPT to ...`, followed by `#AI` on subsequent lines for the same task. The instructor also asks students to understand the code and rewrite it using syntax discussed in class.

| Requirement | Repository status |
| --- | --- |
| Real data collected through an API or web scraping, at least 1,000 rows, five variables and one categorical variable | The fixed snapshot contains 4,446 rows and 23 columns, including employer board and department. The proposal links both APIs. The current scripts begin with the collected CSV. |
| At most 50% of the code sourced from generative AI | Both Python scripts are AI-sourced reference implementations. Counting both in full yields 100% for the current scripts. The citations document that origin. A submission meeting the cap requires substantive code independently developed by the team. |
| Use classroom coding techniques and at least two libraries new to the class | Verify library choices against the course modules. Review the regular-expression parsing, NumPy selection and grouped sampling against the syntax taught in class. |
| One Jupyter notebook with analysis, visualizations, interpretation, limitations and a final-cell summary of up to 500 words | The repository currently contains scripts and tables. The notebook, visualizations and team-written summary are pending. |
| Presentation slides (PDF) and a 7–10 minute video (MP4) | Pending. All team members must participate, explain the analysis and demonstrate the code live. |

The course prohibits AI assistance in choosing the topic or drafting the proposal and project summary. It permits proofreading for grammar, spelling and clarity. The proposal file archived here is an AI-generated draft. The team should use its own original proposal for submission and write the notebook summary independently.
