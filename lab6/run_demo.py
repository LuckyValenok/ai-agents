"""Выполняет tripmate_graph.ipynb как две сессии в двух процессах ядра.

    uv run lab6/run_demo.py

Ядро 1: код + граф + «Первый запуск». Ядро 2 (новый процесс): код + «После перезапуска» + оценка.
Состояние диалога между ними переживает перезапуск благодаря checkpointer (checkpoints.sqlite),
профиль — благодаря store (store.sqlite).
"""
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
NOTEBOOK = HERE / "tripmate_graph.ipynb"
PHASES = [{"setup", "kb", "session1"}, {"setup", "kb", "session2"}]
FRESH = ["checkpoints.sqlite", "checkpoints.sqlite-wal", "checkpoints.sqlite-shm", "store.sqlite",
         "store.sqlite-wal", "store.sqlite-shm", "index.json", "index.meta.json"]


def main() -> None:
    for name in FRESH:
        (HERE / name).unlink(missing_ok=True)
    for note in (HERE / "notes").glob("*.md"):
        note.unlink()
    nb = nbformat.read(NOTEBOOK, as_version=4)
    client = NotebookClient(nb, timeout=1200, kernel_name="python3", resources={"metadata": {"path": str(HERE)}})
    for n, tags in enumerate(PHASES, 1):
        with client.setup_kernel():
            for index, cell in enumerate(nb.cells):
                if cell.cell_type == "code" and tags & set(cell.metadata.get("tags", [])):
                    client.execute_cell(cell, index)
        print(f"ядро {n}: выполнено")
    nbformat.write(nb, NOTEBOOK)
    print(f"сохранено: {NOTEBOOK}")


if __name__ == "__main__":
    main()
