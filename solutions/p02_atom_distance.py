"""Gold for p02: Euclidean distance between the CG atoms of the two catalytic aspartates in 1HSG."""
from pathlib import Path

from ._common import atom_coord, euclidean, first_model, get_atom, load_structure


def solve(data_dir):
    model = first_model(load_structure(Path(data_dir) / "1HSG.pdb"))
    a = atom_coord(get_atom(model, "A", 25, "CG"))
    b = atom_coord(get_atom(model, "B", 25, "CG"))
    return {"distance": round(euclidean(a, b), 4)}
