# Data provenance

The three PDB files in this folder are official coordinate entries downloaded
from the RCSB PDB (`https://files.rcsb.org/download/<PDBID>.pdb`) and committed
here. The benchmark needs no downloads, no API calls and no network access at
run time. PDB atomic coordinates are in the public domain.

Dates below are the official RCSB deposit and initial-release dates. The
experimental method and resolution are taken from the PDB header (`EXPDTA` and
`REMARK 2`).

## Entries

| File | PDB ID | Title (short) | Method | Resolution | Deposited | Released | Used by |
|---|---|---|---|---|---|---|---|
| `1HSG.pdb` | 1HSG | HIV-1 protease with L-735,524 (indinavir, residue name MK1) | X-ray diffraction | 2.00 Å | 1995-03-31 | 1996-04-03 | p01, p02 |
| `1M17.pdb` | 1M17 | EGFR kinase domain with erlotinib (residue name AQ4) | X-ray diffraction | 2.60 Å | 2002-06-17 | 2002-09-04 | p03, p05 |
| `3PTB.pdb` | 3PTB | Beta-trypsin with benzamidine (residue name BEN) and a calcium ion (CA) | X-ray diffraction | 1.70 Å | 1982-09-27 | 1983-01-18 | p04 |

Sizes: `1M17.pdb` is 247 KB, `3PTB.pdb` is 179 KB, `1HSG.pdb` is 164 KB. Total data is well under 1 MB.

## Notes

- **1HSG.** A two-chain (A, B) HIV-1 protease dimer (NY5 isolate) with the
  inhibitor L-735,524 (indinavir; hetero residue name `MK1` in chain B) and
  crystallographic waters. The deposited title says "HIV II protease"; the
  polymer entity is HIV-1 protease. No alternate locations and no insertion
  codes. The catalytic aspartates are residue 25 in each chain. The title
  line mentions "1.9 angstroms"; the header `REMARK 2` resolution is 2.00 Å,
  which is what this benchmark uses.
- **1M17.** A single chain (A) of the EGFR tyrosine kinase domain with
  erlotinib (`AQ4` at residue 999) and 20 waters. Some protein residues have
  alternate locations (including Asp831 in the binding-site shell, where the
  two altlocs of OD2 sit on different sides of the 4.0 Å cutoff). That is why
  the binding-site task states an explicit altloc rule. No insertion codes.
- **3PTB.** A single chain (A) of beta-trypsin with benzamidine (`BEN`), one
  calcium ion (`CA`) and 62 waters. Three standard residues have insertion
  codes (`A:184A`, `A:188A`, `A:221A`). They are not hetero groups, but they
  are the reason a parser must not silently drop insertion codes.

Source: RCSB PDB, https://www.rcsb.org/ (entries 1HSG, 1M17, 3PTB).
