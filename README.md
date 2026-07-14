# Resume Screening System

A Python project scaffold for screening resume CSV data against job description CSV data.

## Project Structure

- `data/raw/` - Source CSV files such as `Resume.csv` and `monster_com-job_sample.csv`.
- `data/resumes/` - Empty folder reserved for resume files.
- `data/job_descriptions/` - Optional folder for separate job description files.
- `data/processed/` - Cleaned resumes, cleaned jobs, and extracted skills.
- `notebooks/` - Exploratory notebook work.
- `src/` - Reusable project modules.
- `outputs/` - Candidate scores, rankings, charts, and skill gap reports.

## Setup

```bash
pip install -r requirements.txt
```

## Expected CSV Columns

`data/raw/Resume.csv`

```csv
candidate,resume_text
```

`data/raw/monster_com-job_sample.csv`

```csv
job_title,job_description
```

## Run

```bash
python -m src.app
```
