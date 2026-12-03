"""Load and validate task YAML files."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = [
    "id", "family", "theme", "title", "tier", "category",
    "prompt", "inputs", "answer_file", "gold", "scoring",
]
FAMILIES = ["inventory", "geometry", "binding_site", "heteroatoms", "annotation"]
TIERS = ["easy", "medium", "hard"]


def load_task(path):
    task = yaml.safe_load(Path(path).read_text())
    missing = [k for k in REQUIRED if k not in task]
    if missing:
        raise ValueError(f"{path}: missing keys {missing}")
    if task["family"] not in FAMILIES or task["tier"] not in TIERS:
        raise ValueError(f"{path}: bad family/tier")
    for rel in task["inputs"]:
        if not (ROOT / rel).is_file():
            raise FileNotFoundError(f"{path}: input {rel} not found")
    return task


def load_all(tasks_dir=None, only=None):
    tasks_dir = Path(tasks_dir) if tasks_dir else ROOT / "tasks"
    tasks = [load_task(p) for p in sorted(tasks_dir.glob("*.yaml"))]
    if only:
        tasks = [t for t in tasks if t["id"] in only]
    return tasks
