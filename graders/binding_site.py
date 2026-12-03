"""Grader for the "binding_site" family."""
from functools import partial

from .base import grade_task

ALLOWED_MODES = {"id_set"}

grade = partial(grade_task, allowed_modes=ALLOWED_MODES)
