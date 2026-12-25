# Statistical Analysis of Online Learning Preferences

A Python script that cleans student survey CSV data and computes descriptive statistics, platform preference breakdowns, and correlation metrics for online learning platforms.

## Features
- Cleans raw survey CSV files by normalizing text fields and filtering malformed or out-of-range responses.
- Calculates mean, median, and sample standard deviation for weekly study hours, satisfaction scores, and completion rates.
- Computes Pearson correlation between weekly study hours, satisfaction, and course completion.
- Exports a formatted text summary (`summary_report.txt`).

## Run Locally
```bash
python3 analyze_survey.py
```

To use your own dataset, replace `sample_survey.csv` with a CSV containing these columns:
`student_id,platform,preferred_format,weekly_hours,satisfaction_score,completion_rate`

## Run Tests
```bash
python3 -m unittest discover -v
```
