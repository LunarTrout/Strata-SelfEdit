"""Diagnose case 185: which links exist, and where bare's chain breaks."""
import json
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
e = json.loads((LAB / 'official.json').read_text())['examples'][185]
inp = e['input']
print('GOLD', e.get('output') or e.get('target'))
for line in inp.split('\n'):
    if line.strip():
        print('|', line.strip())