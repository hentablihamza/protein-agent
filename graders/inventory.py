"""Grader for the "inventory" family."""
from functools import partial

from .base import grade_task

ALLOWED_MODES = {"number", "exact", "id_set", "ordered_list"}

grade = partial(grade_task, allowed_modes=ALLOWED_MODES)
