"""Выполняет tripmate_rag.ipynb с чистого состояния: индекс строится заново, профили задаются в ноутбуке.

    uv run lab5/run_demo.py
"""
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
NOTEBOOK = HERE / "tripmate_rag.ipynb"
RUN_TAGS = {"setup", "demo"}  # ячейка «Живой диалог» (input()) не выполняется


def main() -> None:
    for name in ("index.json", "index.meta.json", "memory.json"):
        (HERE / name).unlink(missing_ok=True)
    nb = nbformat.read(NOTEBOOK, as_version=4)
    client = NotebookClient(nb, timeout=1200, kernel_name="python3", resources={"metadata": {"path": str(HERE)}})
    with client.setup_kernel():
        for index, cell in enumerate(nb.cells):
            if cell.cell_type == "code" and RUN_TAGS & set(cell.metadata.get("tags", [])):
                client.execute_cell(cell, index)
    nbformat.write(nb, NOTEBOOK)
    print(f"сохранено: {NOTEBOOK}")


if __name__ == "__main__":
    main()
