"""Helpers shared by the reference solutions. Every solution is ``solve(data_dir) -> dict``.

Parser and atom-selection conventions used by every task
--------------------------------------------------------
* Parse with ``Bio.PDB.PDBParser(QUIET=True)`` and use the first model only.
* If an atom has alternate locations, use the altloc with the highest occupancy;
  if occupancies are tied, use the alphabetically first altloc identifier.
* Residue labels are ``{chain}:{resnum}``, or ``{chain}:{resnum}{icode}`` when
  the insertion code is not blank (for example ``A:184A``).
* A residue is "standard" when its PDB hetero flag is blank (ATOM records).
"""
from pathlib import Path

import numpy as np
from Bio.PDB import PDBParser


def load_structure(path, structure_id=None):
    path = Path(path)
    sid = structure_id or path.stem
    return PDBParser(QUIET=True).get_structure(sid, str(path))


def first_model(structure):
    return structure[0]


def selected_atom(atom):
    """Resolve a (possibly disordered) atom to a single altloc."""
    if not atom.is_disordered() or not hasattr(atom, "child_dict"):
        return atom
    children = list(atom.child_dict.values())
    children.sort(key=lambda a: (-float(a.get_occupancy()), a.altloc))
    return children[0]


def atom_coord(atom):
    return np.asarray(selected_atom(atom).get_coord(), dtype=np.float64)


def get_residue(model, chain_id, resseq, icode=" "):
    for res in model[chain_id]:
        if res.id[1] == resseq and res.id[2] == icode:
            return res
    raise KeyError(f"residue {chain_id}:{resseq}{icode!r} not found")


def get_atom(model, chain_id, resseq, atom_name, icode=" "):
    return selected_atom(get_residue(model, chain_id, resseq, icode)[atom_name])


def residue_label(chain, res):
    icode = (res.id[2] or " ").strip()
    return f"{chain.id}:{res.id[1]}{icode}"


def label_sort_key(label):
    chain, rest = label.split(":", 1)
    sign = 1
    if rest.startswith("-"):
        sign = -1
        rest = rest[1:]
    digits = ""
    while rest and rest[0].isdigit():
        digits += rest[0]
        rest = rest[1:]
    return (chain, sign * int(digits or 0), rest)


def is_standard_residue(res):
    return res.id[0] == " "


def find_by_resname(model, resname):
    name = resname.strip()
    found = []
    for chain in model:
        for res in chain:
            if res.get_resname().strip() == name:
                found.append((chain, res))
    return found


def euclidean(a, b):
    return float(np.linalg.norm(a - b))
