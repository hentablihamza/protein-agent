"""Negative control: writes an empty answer. Must score 0 (checks the graders cannot be fooled)."""
import json
import sys
from pathlib import Path

work = Path(sys.argv[1])
(work / "answer.json").write_text(json.dumps({}))
