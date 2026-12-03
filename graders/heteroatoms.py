"""Grader for the "heteroatoms" family."""
from functools import partial

from .base import grade_task

ALLOWED_MODES = {"dict_exact", "dict_number"}

grade = partial(grade_task, allowed_modes=ALLOWED_MODES)
