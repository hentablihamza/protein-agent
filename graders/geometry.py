"""Grader for the "geometry" family."""
from functools import partial

from .base import grade_task

ALLOWED_MODES = {"number"}

grade = partial(grade_task, allowed_modes=ALLOWED_MODES)
