"""Build a matched parent-repeat contrast bundle from official dev cases via contrast_cycle.prepare."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import contrast_cycle as c

trial, case = sys.argv[1], sys.argv[2]
control_trial, control_case = sys.argv[3], sys.argv[4]
repeats = int(sys.argv[5]) if len(sys.argv) > 5 else 3
out = c.prepare(trial, case, control_trial, control_case, repeats)
print(out)