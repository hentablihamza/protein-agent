# Scorecards

JSON scorecards from the runner live in this folder. Environment for the committed runs: Python 3.11.18, Biopython 1.88.

| Theme | Baseline passed | Baseline mean score | Null agent passed |
|---|---|---|---|
| Structure inventory | 1/1 | 100% | 0/1 |
| Geometry | 1/1 | 100% | 0/1 |
| Binding site | 1/1 | 100% | 0/1 |
| Heteroatom inventory | 1/1 | 100% | 0/1 |
| Annotation and quality | 1/1 | 100% | 0/1 |
| **All** | **5/5** | **100%** | **0/5** |

- **Baseline** (`python -m runner.baseline`, [`baseline.json`](baseline.json)) is a plain Biopython script, one function per task, taken from the same reference code that generates the gold files. It is a **sanity check of the graders and of the I/O contract, not a model**: it must score about 100%. It does not measure any AI agent.
- **Null agent** ([`null_agent.json`](null_agent.json)) writes an empty answer and must score 0, which shows the graders cannot be satisfied by doing nothing.
- `python -m tools.check_graders` also corrupts every gold field in turn and checks that the grader rejects it.

Scorecards for real agents are added by running the runner with that agent's command (see the repository README).
