"""Gold for p05: resolution (REMARK 2) and experimental method (EXPDTA) from the 1M17 header."""
from pathlib import Path

from ._common import load_structure


def solve(data_dir):
    structure = load_structure(Path(data_dir) / "1M17.pdb")
    return {
        "resolution": structure.header["resolution"],
        "method": structure.header["structure_method"],
    }
