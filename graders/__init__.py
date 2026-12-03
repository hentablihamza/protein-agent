"""Per-family graders. ``grade_for(task)`` returns the scoring function of a task's family."""
from . import annotation, binding_site, geometry, heteroatoms, inventory

FAMILIES = {
    "inventory": inventory.grade,
    "geometry": geometry.grade,
    "binding_site": binding_site.grade,
    "heteroatoms": heteroatoms.grade,
    "annotation": annotation.grade,
}


def grade_for(task):
    return FAMILIES[task["family"]]
