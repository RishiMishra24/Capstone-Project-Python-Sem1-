"""TaskFlow: a small, file-backed productivity tracker and analyzer."""
from __future__ import annotations

import argparse
import csv
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

FIELDS = ["id", "title", "category", "priority", "status", "due_date", "created_at", "completed_at", "notes"]
CATEGORIES = {"Work", "Study", "Personal", "Health", "Other"}
PRIORITIES = {"Low", "Medium", "High"}
STATUSES = {"Pending", "In Progress", "Completed"}
DATE_FORMAT = "%Y-%m-%d"


class TaskError(Exception):
    """Expected validation, lookup, or storage error shown cleanly to users."""


def validate_task(task: dict, *, today: date | None = None) -> dict:
    today = today or date.today()
    normalized = {key: str(task.get(key, "")).strip() for key in FIELDS}
    if not normalized["title"]:
        raise TaskError("Title cannot be empty.")
    if normalized["category"] not in CATEGORIES:
        raise TaskError(f"Category must be one of: {', '.join(sorted(CATEGORIES))}.")
    if normalized["priority"] not in PRIORITIES:
        raise TaskError(f"Priority must be one of: {', '.join(sorted(PRIORITIES))}.")
    if normalized["status"] not in STATUSES:
        raise TaskError(f"Status must be one of: {', '.join(sorted(STATUSES))}.")
    if normalized["due_date"]:
        try:
            datetime.strptime(normalized["due_date"], DATE_FORMAT)
        except ValueError as exc:
            raise TaskError("Due date must use YYYY-MM-DD.") from exc
    if not normalized["id"] or not normalized["created_at"]:
        raise TaskError("Task ID and created timestamp are required.")
    if normalized["status"] == "Completed" and not normalized["completed_at"]:
        normalized["completed_at"] = datetime.now().isoformat(timespec="seconds")
    if normalized["status"] != "Completed":
        normalized["completed_at"] = ""
    return normalized


class TaskStore:
    """CSV persistence with validation and safe failure messages."""
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write([])

    def _write(self, tasks: Iterable[dict]) -> None:
        try:
            with self.path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(tasks)
        except OSError as exc:
            raise TaskError(f"Could not save tasks: {exc}") from exc

    def all(self) -> list[dict]:
        try:
            with self.path.open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames != FIELDS:
                    raise TaskError("CSV file has an unexpected header; restore the sample header or choose another file.")
                tasks = [validate_task(row) for row in reader]
            return tasks
        except OSError as exc:
            raise TaskError(f"Could not read tasks: {exc}") from exc
        except (csv.Error, UnicodeError) as exc:
            raise TaskError(f"Task file is invalid: {exc}") from exc

    def add(self, title: str, category: str, priority: str, due_date: str = "", notes: str = "") -> dict:
        tasks = self.all()
        task = validate_task({"id": str(max((int(t["id"]) for t in tasks), default=0) + 1),
            "title": title, "category": category, "priority": priority, "status": "Pending",
            "due_date": due_date, "created_at": datetime.now().isoformat(timespec="seconds"),
            "completed_at": "", "notes": notes})
        tasks.append(task)
        self._write(tasks)
        return task

    def update(self, task_id: str, **changes) -> dict:
        tasks = self.all()
        for index, task in enumerate(tasks):
            if task["id"] == str(task_id):
                task.update({k: str(v).strip() for k, v in changes.items() if k in FIELDS and k not in {"id", "created_at"}})
                tasks[index] = validate_task(task)
                self._write(tasks)
                return tasks[index]
        raise TaskError(f"Task {task_id} was not found.")

    def delete(self, task_id: str) -> dict:
        tasks = self.all()
        remaining = [t for t in tasks if t["id"] != str(task_id)]
        if len(remaining) == len(tasks):
            raise TaskError(f"Task {task_id} was not found.")
        self._write(remaining)
        return next(t for t in tasks if t["id"] == str(task_id))

    def search(self, query: str = "", status: str = "", category: str = "") -> list[dict]:
        q = query.casefold().strip()
        return [t for t in self.all() if (not q or q in " ".join(t.values()).casefold())
            and (not status or t["status"] == status) and (not category or t["category"] == category)]


def analyze(tasks: list[dict], output_dir: str | Path) -> tuple[pd.DataFrame, dict]:
    """Summarize task completion and save clearly labeled PNG charts."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(tasks, columns=FIELDS)
    if frame.empty:
        frame = pd.DataFrame(columns=FIELDS)
    frame["created_at"] = pd.to_datetime(frame["created_at"], errors="coerce")
    frame["completed_at"] = pd.to_datetime(frame["completed_at"], errors="coerce")
    counts = frame["status"].value_counts().reindex(["Pending", "In Progress", "Completed"], fill_value=0)
    total = len(frame)
    completed = int(counts["Completed"])
    rate = round(completed / total * 100, 1) if total else 0.0
    completion_by_day = (frame.dropna(subset=["completed_at"]).assign(day=lambda d: d["completed_at"].dt.date)
                         .groupby("day").size().sort_index())
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = ["#e9a23b", "#4b91d1", "#48a879"]
    ax.bar(counts.index, counts.values, color=colors)
    ax.set(title="Tasks by Status", ylabel="Number of tasks", xlabel="Status")
    ax.set_ylim(bottom=0)
    for i, value in enumerate(counts.values): ax.text(i, value, str(value), ha="center", va="bottom")
    fig.tight_layout(); fig.savefig(out / "tasks_by_status.png", dpi=150); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    if len(completion_by_day):
        ax.plot([str(x) for x in completion_by_day.index], completion_by_day.values, marker="o", color="#277da1")
        ax.tick_params(axis="x", rotation=30)
    else:
        ax.text(.5, .5, "No completed tasks yet", ha="center", va="center", transform=ax.transAxes)
    ax.set(title="Task Completion Trend", ylabel="Tasks completed", xlabel="Completion date")
    ax.set_ylim(bottom=0); fig.tight_layout(); fig.savefig(out / "completion_trend.png", dpi=150); plt.close(fig)
    by_category = frame.groupby("category").size().sort_values(ascending=False).to_dict() if total else {}
    summary = {"total": total, "completed": completed, "completion_rate": rate,
        "pending": int(counts["Pending"]), "in_progress": int(counts["In Progress"]),
        "by_category": by_category, "completed_by_day": {str(k): int(v) for k, v in completion_by_day.items()}}
    return frame, summary


def print_tasks(tasks: list[dict]) -> None:
    if not tasks:
        print("No matching tasks."); return
    print(f"{'ID':<4} {'Task':<28} {'Category':<10} {'Priority':<9} {'Status':<12} {'Due date':<10}")
    print("-" * 80)
    for t in tasks:
        print(f"{t['id']:<4} {t['title'][:27]:<28} {t['category']:<10} {t['priority']:<9} {t['status']:<12} {t['due_date'] or '—':<10}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TaskFlow productivity tracker")
    parser.add_argument("--data", default="data/tasks.csv", help="CSV database path")
    parser.add_argument("--charts", default="evidence", help="Chart output directory")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all tasks")
    add = sub.add_parser("add", help="Add a task")
    add.add_argument("title"); add.add_argument("--category", choices=sorted(CATEGORIES), default="Other")
    add.add_argument("--priority", choices=sorted(PRIORITIES), default="Medium"); add.add_argument("--due", default=""); add.add_argument("--notes", default="")
    upd = sub.add_parser("update", help="Update task fields")
    upd.add_argument("id"); upd.add_argument("--title"); upd.add_argument("--category", choices=sorted(CATEGORIES)); upd.add_argument("--priority", choices=sorted(PRIORITIES)); upd.add_argument("--status", choices=sorted(STATUSES)); upd.add_argument("--due"); upd.add_argument("--notes")
    delete = sub.add_parser("delete", help="Delete a task"); delete.add_argument("id")
    search = sub.add_parser("search", help="Search and filter tasks"); search.add_argument("query", nargs="?", default=""); search.add_argument("--status", choices=sorted(STATUSES), default=""); search.add_argument("--category", choices=sorted(CATEGORIES), default="")
    sub.add_parser("analyze", help="Print metrics and create charts")
    args = parser.parse_args(argv)
    try:
        store = TaskStore(args.data)
        if args.command == "add":
            t = store.add(args.title, args.category, args.priority, args.due, args.notes); print(f"Added task {t['id']}: {t['title']}")
        elif args.command == "list": print_tasks(store.all())
        elif args.command == "update":
            changes = {"title": args.title, "category": args.category, "priority": args.priority, "status": args.status, "due_date": args.due, "notes": args.notes}
            t = store.update(args.id, **{k: v for k, v in changes.items() if v is not None}); print(f"Updated task {t['id']}: {t['title']} [{t['status']}]")
        elif args.command == "delete": print(f"Deleted task {store.delete(args.id)['id']}.")
        elif args.command == "search": print_tasks(store.search(args.query, args.status, args.category))
        elif args.command == "analyze":
            _, s = analyze(store.all(), args.charts)
            print(f"Productivity summary: {s['total']} total | {s['completed']} completed | {s['completion_rate']:.1f}% completion rate")
            print(f"Pending: {s['pending']} | In progress: {s['in_progress']} | By category: {s['by_category']}")
            print(f"Charts saved to: {Path(args.charts).resolve()}")
        return 0
    except TaskError as exc:
        print(f"Error: {exc}"); return 2
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}"); return 2


if __name__ == "__main__":
    raise SystemExit(main())
