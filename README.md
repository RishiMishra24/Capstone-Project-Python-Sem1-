# TaskFlow — productivity tracker

TaskFlow is a single command-line application for recording personal or school tasks, updating their progress, searching and filtering records, and reviewing productivity with Pandas summaries and Matplotlib charts. It stores records in one portable CSV file; the Python source, sample records, test cases, charts, and report are kept together in this project folder.

## Requirements and start

- Python 3.10 or newer
- Install dependencies: `python -m pip install -r requirements.txt`
- From this folder, start with the sample records: `python taskflow.py list`
- Start a clean tracker by choosing a new data path: `python taskflow.py --data data/my_tasks.csv list`

Run commands from the project folder. The default database is `data/tasks.csv`; chart images go into `evidence/`. Options such as `--data` and `--charts` come before the subcommand.

## Commands

```text
python taskflow.py list
python taskflow.py add "Read chapter 4" --category Study --priority High --due 2026-12-20
python taskflow.py update 2 --status Completed
python taskflow.py update 1 --priority Low --notes "Moved to next week"
python taskflow.py search report --status Pending
python taskflow.py search --category Work
python taskflow.py delete 3
python taskflow.py analyze
```

Categories: Work, Study, Personal, Health, Other. Priorities: Low, Medium, High. Statuses: Pending, In Progress, Completed. Higher priority is a planning signal; tasks are not silently reordered or scored. IDs are assigned automatically. Dates use `YYYY-MM-DD`; due dates may be omitted. Completing a task records its completion timestamp. Reopening it clears that timestamp.

## CSV fields and design

`id`, `title`, `category`, `priority`, `status`, `due_date`, `created_at`, `completed_at`, `notes`. A CSV file was chosen for portability, human readability, and convenient export. IDs are stable through edits and deletions. The analysis reports counts by status, completion rate, category counts, and completions per day. It exports a status bar chart and completion trend line chart. An empty database is supported and produces a clear no-data trend chart.

## Validation and error handling

The app rejects blank titles, unknown categories/priorities/statuses, malformed dates, missing IDs, malformed CSV headers, and unknown task IDs. Expected problems print a short `Error:` message and return exit code 2; successful commands return 0. Input choices are also constrained by CLI options. No database is modified when validation fails.

## Project files

- `taskflow.py` — complete application and analysis logic.
- `data/tasks.csv` — sample records for the demonstration.
- `tests/test_taskflow.py` — standard-library unit tests for CRUD, validation, filtering, and analysis.
- `evidence/` — generated charts, CRUD demonstration, test results, and captured CLI output.
- `REPORT.md` — short phase-by-phase project report and findings.

Run checks from the project folder: `python -m unittest discover -s tests -v`. Then regenerate the charts and metrics with `python taskflow.py analyze`.
