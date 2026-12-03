import argparse
from contextlib import closing
from datetime import date
from pathlib import Path
import sqlite3
import sys


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    due_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'done'))
)
"""


def task_title(value):
    title = value.strip()
    if not 1 <= len(title) <= 120 or not title.isprintable():
        raise argparse.ArgumentTypeError("Укажите название от 1 до 120 печатных символов.")
    return title


def due_date(value):
    try:
        if date.fromisoformat(value).isoformat() == value:
            return value
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Укажите существующую дату в формате ГГГГ-ММ-ДД.")


def add_task(connection, args):
    row = connection.execute(
        "INSERT INTO tasks (title, due_date) VALUES (?, ?)", (args.title, args.due)
    )
    print(f"Создано задание №{row.lastrowid}.")
    return 0


def list_tasks(connection, args):
    rows = connection.execute(
        """
        SELECT id, status, due_date, title
        FROM tasks
        WHERE ? = 'all' OR status = ?
        ORDER BY due_date, id
        """,
        (args.status, args.status),
    ).fetchall()
    if not rows:
        print("Заданий нет.")
        return 0

    print("ID\tСтатус\tСрок\tНазвание")
    for task_id, status, deadline, title in rows:
        print(f"{task_id}\t{status}\t{deadline}\t{title}")
    return 0


def complete_task(connection, args):
    result = connection.execute("UPDATE tasks SET status = 'done' WHERE id = ?", (args.id,))
    return report_change(result, args.id, "выполнено")


def reschedule_task(connection, args):
    result = connection.execute(
        "UPDATE tasks SET due_date = ? WHERE id = ?", (args.due, args.id)
    )
    return report_change(result, args.id, f"перенесено на {args.due}")


def delete_task(connection, args):
    result = connection.execute("DELETE FROM tasks WHERE id = ?", (args.id,))
    return report_change(result, args.id, "удалено")


def report_change(result, task_id, action):
    if result.rowcount == 0:
        print(f"Задание №{task_id} не найдено.", file=sys.stderr)
        return 1
    print(f"Задание №{task_id} {action}.")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Трекер учебных заданий")
    parser.add_argument("--db", type=Path, default=Path("study-tasks.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="Добавить задание")
    add.add_argument("title", type=task_title)
    add.add_argument("--due", type=due_date, required=True)
    add.set_defaults(handler=add_task)

    listing = commands.add_parser("list", help="Показать задания")
    listing.add_argument("--status", choices=("all", "open", "done"), default="all")
    listing.set_defaults(handler=list_tasks)

    complete = commands.add_parser("complete", help="Отметить задание выполненным")
    complete.add_argument("id", type=int)
    complete.set_defaults(handler=complete_task)

    reschedule = commands.add_parser("reschedule", help="Изменить срок")
    reschedule.add_argument("id", type=int)
    reschedule.add_argument("--due", type=due_date, required=True)
    reschedule.set_defaults(handler=reschedule_task)

    delete = commands.add_parser("delete", help="Удалить задание")
    delete.add_argument("id", type=int)
    delete.set_defaults(handler=delete_task)
    return parser


def main():
    args = build_parser().parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as connection, connection:
            connection.execute(SCHEMA)
            return args.handler(connection, args)
    except (sqlite3.Error, OverflowError) as error:
        print(f"Ошибка базы данных: {error}", file=sys.stderr)
        return 1
