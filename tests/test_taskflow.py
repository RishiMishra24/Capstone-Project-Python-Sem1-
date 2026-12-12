import tempfile
import unittest
from datetime import date
from pathlib import Path

from taskflow import TaskError, TaskStore, analyze, validate_task


class TaskFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "tasks.csv"
        self.store = TaskStore(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_update_search_delete(self):
        one = self.store.add("Read notes", "Study", "High", "2026-12-20")
        self.assertEqual(one["id"], "1")
        self.store.update("1", status="Completed")
        self.assertTrue(self.store.all()[0]["completed_at"])
        self.assertEqual(len(self.store.search("READ", status="Completed")), 1)
        self.store.delete("1")
        self.assertEqual(self.store.all(), [])

    def test_invalid_title_category_priority_status_and_date(self):
        base = {"id": "1", "title": "Valid", "category": "Study", "priority": "Low", "status": "Pending", "due_date": "", "created_at": "2026-12-01T10:00:00"}
        for field, value in [("title", " "), ("category", "Unknown"), ("priority", "Urgent"), ("status", "Blocked"), ("due_date", "31/12/2026")]:
            with self.subTest(field=field):
                with self.assertRaises(TaskError):
                    validate_task({**base, field: value})

    def test_unknown_id_and_boundary_empty_database(self):
        with self.assertRaises(TaskError): self.store.update("99", status="Completed")
        with self.assertRaises(TaskError): self.store.delete("99")
        _, summary = analyze([], Path(self.tmp.name) / "charts")
        self.assertEqual(summary["total"], 0)
        self.assertEqual(summary["completion_rate"], 0.0)
        self.assertTrue((Path(self.tmp.name) / "charts" / "completion_trend.png").exists())

    def test_duplicate_text_search_and_category_filter(self):
        self.store.add("Write report", "Work", "Medium")
        self.store.add("Report review", "Study", "Low")
        self.assertEqual(len(self.store.search("report")), 2)
        self.assertEqual(len(self.store.search(category="Work")), 1)


if __name__ == "__main__":
    unittest.main()
