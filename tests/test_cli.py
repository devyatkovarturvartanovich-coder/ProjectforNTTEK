import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class StudyTasksTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "tasks.sqlite3"
        self.executable = shutil.which("study-tasks")
        self.assertIsNotNone(self.executable, "Установите study-tasks перед запуском тестов.")

    def invoke(self, *args, expected_code=0):
        result = subprocess.run(
            [self.executable, "--db", str(self.database), *args],
            capture_output=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(result.returncode, expected_code, result.stderr)
        return result

    def add(self, title="Лабораторная", due="2026-12-10"):
        return self.invoke("add", title, "--due", due)

    def listings(self, *args):
        return self.invoke("list", *args).stdout.splitlines()[1:]

    def test_tc01_add_task(self):
        self.assertEqual(self.add("  Решить задачи  ").stdout.strip(), "Создано задание №999.")
        invalid_title = self.invoke("add", "   ", "--due", "2026-12-10", expected_code=2)
        invalid_date = self.invoke("add", "Лишнее", "--due", "2026-02-30", expected_code=2)
        self.assertIn("от 1 до 120", invalid_title.stderr)
        self.assertIn("существующую дату", invalid_date.stderr)
        self.assertEqual(self.listings(), ["1\topen\t2026-12-10\tРешить задачи"])

    def test_tc02_list_and_filter(self):
        self.assertEqual(self.invoke("list").stdout.strip(), "Заданий нет.")
        self.add("Позднее", "2026-12-11")
        self.add("Раньше", "2026-12-08")
        self.add("Тот же срок", "2026-12-08")
        self.invoke("complete", "2")
        self.assertEqual(
            self.listings(),
            [
                "2\tdone\t2026-12-08\tРаньше",
                "3\topen\t2026-12-08\tТот же срок",
                "1\topen\t2026-12-11\tПозднее",
            ],
        )
        self.assertEqual(
            self.listings("--status", "open"),
            ["3\topen\t2026-12-08\tТот же срок", "1\topen\t2026-12-11\tПозднее"],
        )
        self.assertEqual(self.listings("--status", "done"), ["2\tdone\t2026-12-08\tРаньше"])

    def test_tc03_complete_task(self):
        self.add()
        self.assertEqual(self.invoke("complete", "1").stdout.strip(), "Задание №1 выполнено.")
        self.assertEqual(self.invoke("complete", "1").stdout.strip(), "Задание №1 выполнено.")
        error = self.invoke("complete", "99", expected_code=1)
        self.assertIn("Задание №99 не найдено.", error.stderr)
        self.assertEqual(self.listings(), ["1\tdone\t2026-12-10\tЛабораторная"])

    def test_tc04_reschedule_task(self):
        self.add()
        self.add("Контрольная", "2026-12-12")
        self.assertEqual(
            self.invoke("reschedule", "1", "--due", "2026-12-15").stdout.strip(),
            "Задание №1 перенесено на 2026-12-15.",
        )
        error = self.invoke("reschedule", "1", "--due", "2026-12-32", expected_code=2)
        missing = self.invoke("reschedule", "99", "--due", "2026-12-16", expected_code=1)
        self.assertIn("существующую дату", error.stderr)
        self.assertIn("Задание №99 не найдено.", missing.stderr)
        self.assertEqual(
            self.listings(),
            ["2\topen\t2026-12-12\tКонтрольная", "1\topen\t2026-12-15\tЛабораторная"],
        )

    def test_tc05_delete_task(self):
        self.add()
        self.add("Контрольная")
        self.assertEqual(self.invoke("delete", "1").stdout.strip(), "Задание №1 удалено.")
        error = self.invoke("delete", "1", expected_code=1)
        self.assertIn("Задание №1 не найдено.", error.stderr)
        self.assertEqual(self.listings(), ["2\topen\t2026-12-10\tКонтрольная"])
