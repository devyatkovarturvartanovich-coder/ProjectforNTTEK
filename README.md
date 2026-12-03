# Учебные задания

Локальный консольный трекер заданий и сроков для студента. Требуется Python 3.12 или новее. Данные хранятся в SQLite. Установленному приложению для работы достаточно стандартной библиотеки Python.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Команды

```bash
study-tasks add "Подготовить отчёт" --due 2026-12-15
study-tasks list --status open
study-tasks reschedule 1 --due 2026-12-17
study-tasks complete 1
study-tasks delete 1
```

База по умолчанию создаётся в текущем каталоге как `study-tasks.sqlite3`. Для отдельной базы укажите путь перед командой, например `study-tasks --db demo.sqlite3 list`. Команда `delete` удаляет выбранную запись сразу.

## Проверка и сборка

```bash
python -m pip install -r requirements-ci.txt
python -m pip install --no-build-isolation .
python -m unittest discover -s tests -v
python -m build --wheel --no-isolation
```

Материалы итоговой практической работы находятся в папке [coursework](coursework).
