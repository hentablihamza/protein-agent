"""Gold for p03: standard residues with any atom within 4.0 A of any atom of AQ4 in 1M17."""
from pathlib import Path

from ._common import (
    atom_coord,
    euclidean,
    find_by_resname,
    first_model,
    is_standard_residue,
    label_sort_key,
    load_structure,
    residue_label,
)

RADIUS = 4.0
LIGAND = "AQ4"


def solve(data_dir):
    model = first_model(load_structure(Path(data_dir) / "1M17.pdb"))
    hits = find_by_resname(model, LIGAND)
    if len(hits) != 1:
        raise ValueError(f"expected one {LIGAND} residue, found {len(hits)}")
    _, lig_res = hits[0]
    lig_coords = [atom_coord(atom) for atom in lig_res]
    residue_ids = []
    for chain in model:
        for res in chain:
            if res is lig_res or not is_standard_residue(res):
                continue
            if any(euclidean(atom_coord(atom), lc) <= RADIUS for atom in res for lc in lig_coords):
                residue_ids.append(residue_label(chain, res))
    return {"residue_ids": sorted(residue_ids, key=label_sort_key)}
