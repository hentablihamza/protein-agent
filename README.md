# protein-agent

A small, **deterministic, code-graded benchmark for AI agents doing basic protein-structure parsing and annotation** on PDB files. It is a lite suite: five sample tasks, one easy task per theme, each built around a tiny public structure that is committed in the repository. Every task gives the agent a PDB file and a precise prompt, and every grader is plain Python that compares the agent's answer to a gold answer within a stated tolerance, or diffs an ID set. There is no LLM judge anywhere, so a score is reproducible and auditable.

The tasks are the small jobs that quietly go wrong when an agent reads a structure: listing the chains that are actually in the model, measuring a named inter-atomic distance, building a binding-site shell from all ligand atoms rather than from the ligand centroid, counting hetero groups by residue name, and reading resolution and the experimental method from the header.

## How it works

```
tasks/      one YAML per task: prompt, input PDB, gold path, theme, difficulty tier, category tag, scoring spec + tolerances, fixed conventions
data/       three small public PDB entries (committed; no runtime downloads); see data/DATA.md
gold/       expected answers, one JSON per task
solutions/  one reference script per task that REGENERATES its gold answer from data/ (golds are never hand-typed)
graders/    one scoring module per task family + a shared interface (graders/base.py)
runner/     runs any agent over the suite and writes a JSON scorecard; ships a baseline and a null agent
results/    scorecards
tools/      a grader self-test
```

Everything is pinned (`requirements.txt`, Biopython `1.88`). The parser is `Bio.PDB.PDBParser(QUIET=True)`, the first model is used, and radius, atom selection and altloc rules are written into each task prompt. CI runs offline.

Scorecards from the runner are in [`results/`](results/).

## The 5 tasks

| Task | Theme | What the agent must do | Tier | Category |
|---|---|---|---|---|
| `p01_chain_inventory` | Structure inventory | List the chain IDs and the chain count in 1HSG | easy | chain-inventory |
| `p02_atom_distance` | Geometry | Euclidean distance between two named atoms (catalytic Asp CG atoms in 1HSG), tolerance 0.01 Å | easy | geometry |
| `p03_binding_site` | Binding site | Standard residues with any atom within 4.0 Å of any atom of erlotinib (AQ4) in 1M17; all-atom, not centroid; waters and ions excluded | easy | binding-site |
| `p04_heteroatom_count` | Heteroatom inventory | Count HETATM groups by residue name in 3PTB (ligand, waters, ions) | easy | heteroatoms |
| `p05_header_facts` | Annotation and quality | Resolution (Å) and experimental method from the 1M17 header (`REMARK 2` / `EXPDTA`), tolerance 0.01 Å | easy | header |

All five tasks are **easy**: one parse and a single, fully specified calculation. The conventions that usually cause two "correct-looking" answers to diverge (altlocs, insertion codes, all-atom vs centroid shells) are stated in the task YAML and in the prompt the agent sees.

## Failure taxonomy

The category tag on each task, and the per-category numbers in every scorecard (`summary.by_category`), point at these recurring failure modes:

| Failure mode | Typical symptom | Where it shows up here |
|---|---|---|
| Alternate locations missed or mis-handled | A disordered atom is skipped, or the wrong altloc is used. In 1M17, Asp831 has occupancy-tied altlocs whose OD2 atoms sit on different sides of the 4.0 Å cutoff | `p03_binding_site` (and the altloc rule in `p02_atom_distance`) |
| Insertion codes silently dropped | Residue `A:184A` is reported as `A:184`, or is omitted from a parse | 3PTB in `p04_heteroatom_count` contains insertion-coded standard residues (`A:184A`, `A:188A`, `A:221A`); the residue-ID convention is also in the `p03_binding_site` prompt |
| SEQRES residues counted as observed | A chain or residue list is taken from SEQRES rather than from the residues present in the model | `p01_chain_inventory` |
| Binding-site shell from the ligand centroid | Residues are selected by distance to the ligand centre of geometry, not by any-atom to any-atom distance. For 1M17 at 4.0 Å the centroid shell is empty; the all-atom shell has 15 residues | `p03_binding_site` |
| Hetero groups confused with atoms | Carbon-alpha atoms counted under the residue name `CA`, or waters counted as atoms rather than as HOH residues | `p04_heteroatom_count` |
| Header fields mis-read | Resolution taken from the title or from a REMARK other than REMARK 2; method string improvised | `p05_header_facts` |

## The runner I/O contract

For each task the runner creates an empty work directory `W`, copies the task's input files into it (flat, original file names) and writes `W/task.json`:

```json
{"id": "p01_chain_inventory", "family": "inventory", "title": "...", "prompt": "...",
 "inputs": ["1HSG.pdb"], "answer_file": "answer.json"}
```

It then runs your agent command with `W` appended as the last argument:

```
<agent command> W
```

The agent reads `W/task.json` and the input files, and must write a JSON object to `W/answer.json` using the keys named in the prompt, then exit with status 0. The agent never sees gold files, tolerances or graders. A missing or invalid answer file, a non-zero exit code or a timeout scores 0. Answers are graded by the family grader using the scoring list in the task YAML; a task passes only if every scored field passes, and its score is the mean of its field scores.

Scoring modes (see `graders/base.py`): `number` (absolute/relative tolerance), `exact`, `text` (case-insensitive, whitespace collapsed), `id_set` (exact set equality, or Jaccard with a minimum), `ordered_list`, `dict_exact` (keys must match), `dict_number`.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# baseline (sanity check of the graders) and the negative control
python -m runner.run --agent "python -m runner.baseline" --out results/baseline.json
python -m runner.run --agent "python -m runner.null_agent" --out results/null_agent.json

# your own agent: any command that takes the work directory as its last argument
python -m runner.run --agent "python my_agent.py" --name my-agent-v1 --out results/my-agent-v1.json
python -m runner.run --agent "python my_agent.py" --only p01_chain_inventory p03_binding_site

# checks that CI runs
python -m solutions.regenerate_all --out /tmp/gold_regen && diff -r gold /tmp/gold_regen
python -m tools.check_graders
```

The baseline agent is a plain Biopython script that calls the same reference functions used to generate the gold files. It is a sanity check of the graders and of the I/O contract, not a model, and it should score 100%. It does not measure any AI agent.

## Add a task

1. Put any new small PDB file in `data/` and record it in `data/DATA.md`. Do not add a runtime download.
2. Write `solutions/<id>.py` with `solve(data_dir) -> dict` that computes the answer from the files in `data_dir`, following the parser and altloc conventions in `solutions/_common.py`.
3. Write `tasks/<id>.yaml` with `id`, `family`, `theme`, `title`, `tier` (easy/medium/hard), `category`, `prompt` (state every definition, radius, atom selection and tie-break), `inputs`, `answer_file: answer.json`, `gold: gold/<id>.json`, optional `conventions`, and a `scoring` list (key, mode, tolerance).
4. Run `python -m solutions.regenerate_all` to create the gold file, then `python -m runner.run --agent "python -m runner.baseline"` and `python -m tools.check_graders`. The baseline must still pass and the corrupted answers must fail.
5. Add the task to the table above.

A task is only acceptable if the prompt is unambiguous: two correct implementations of the prompt must give the same gold answer within the stated tolerance.

## Notes and limitations

- This is a lite sample of five easy tasks, not a complete structure-analysis benchmark. There is no secondary-structure assignment, no SASA or buried-fraction task, and no clash test.
- The committed structures are small X-ray entries (one or two chains, one bound ligand). 1M17 has alternate locations; 3PTB has insertion codes; 1HSG has neither.
- Gold answers depend on the pinned Biopython version and on the conventions above; CI regenerates and diffs them on every push.

## Author

**Hamza Hentabli, Ph.D.** - AI/ML for drug discovery and cheminformatics.

- Google Scholar: <https://scholar.google.com/citations?user=-7dUlnMAAAAJ>
- ORCID: <https://orcid.org/0000-0002-9530-2815>
- LinkedIn: <https://www.linkedin.com/in/hentabli-hamza/>

If you use this benchmark, please cite it with the metadata in [`CITATION.cff`](CITATION.cff).
