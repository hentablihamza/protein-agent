"""Grader for the "annotation" family."""
from functools import partial

from .base import grade_task

ALLOWED_MODES = {"number", "exact", "text"}

grade = partial(grade_task, allowed_modes=ALLOWED_MODES)
