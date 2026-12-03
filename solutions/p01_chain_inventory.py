"""Gold for p01: chain IDs and chain count in the first model of 1HSG."""
from pathlib import Path

from ._common import first_model, load_structure


def solve(data_dir):
    model = first_model(load_structure(Path(data_dir) / "1HSG.pdb"))
    chain_ids = [chain.id for chain in model]
    return {"n_chains": len(chain_ids), "chain_ids": chain_ids}
