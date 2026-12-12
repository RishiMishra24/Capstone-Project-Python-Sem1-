# TaskFlow project report

## Phase 1 — Design and planning

TaskFlow addresses the need to capture tasks in a consistent place and see what remains. Each record has a stable ID, title, category, priority, status, optional due date, created timestamp, completion timestamp, and notes. Categories use a fixed list; priority and status each use three explicit levels. The application uses a portable CSV file as its local store. The CLI is the expected interaction format, and analysis produces a concise text summary plus labeled PNG charts.

## Phase 2 — Implementation and storage

The Python application supports add, update, delete, list, and text/status/category search. CSV records persist between runs. Validation occurs before a write, IDs are assigned automatically, and completion timestamps are added and cleared as tasks change status. The sample data in `data/tasks.csv` demonstrates work, study, health, and personal records. See `README.md` for copyable commands.

## Phase 3 — Analysis and visualization

Pandas calculates status totals, category totals, the completed-task share, and completions grouped by completion date. Matplotlib creates `evidence/tasks_by_status.png` and `evidence/completion_trend.png`. For the six included sample records, the expected summary is:

| Measure | Sample result |
|---|---:|
| Total tasks | 6 |
| Completed | 3 |
| Completion rate | 50.0% |
| In progress | 1 |
| Pending | 2 |
| Categories | Work 2, Study 2, Health 1, Personal 1 |

The sample completions occur on three separate dates, one completion per date. The completion rate is a snapshot of current task statuses, while the trend chart uses completion timestamps; together they show current workload and the pace of finished work.

![Tasks by status](evidence/tasks_by_status.png)

![Daily completion trend](evidence/completion_trend.png)

## Phase 4 — Testing and exception handling

The test suite covers successful create/update/search/delete, invalid title/category/priority/status/date values, unknown task IDs, case-insensitive search, category filtering, and the empty-data analysis boundary. Run it with `python -m unittest discover -s tests -v`. Expected user errors are caught and printed clearly; commands return exit code 2 for these errors. Full run output belongs in `evidence/test_results.txt`.

## Phase 5 — Demonstration and conclusion

This folder is the complete runnable project. The included terminal trace demonstrates listing and analysis; the two chart files provide visual evidence. The design keeps the workflow small enough for a student project but uses modular storage, validation, and analysis functions so each concern is understandable. CSV supports easy inspection and backup. For a multi-user deployment, CSV would need replacement with a transactional database; that is outside this local single-user project.

Evidence files include `evidence/crud_trace.txt` (add, update, search, delete, and empty-list flow), `evidence/test_results.txt` (four passing tests), `evidence/analysis_output.txt`, `evidence/list_output.txt`, and `evidence/validation_output.txt` (invalid input and exit status).

## Reproduction

From this directory, install `requirements.txt`, run the tests, then run `python taskflow.py list` and `python taskflow.py analyze`. All commands use the bundled sample data by default.
