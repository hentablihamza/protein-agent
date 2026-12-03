"""Gold for p04: HETATM group counts by residue name in 3PTB."""
from collections import Counter
from pathlib import Path

from ._common import first_model, is_standard_residue, load_structure


def solve(data_dir):
    model = first_model(load_structure(Path(data_dir) / "3PTB.pdb"))
    counts = Counter()
    for chain in model:
        for res in chain:
            if not is_standard_residue(res):
                counts[res.get_resname().strip()] += 1
    return {"counts": dict(sorted(counts.items()))}
