import sys
sys.path.insert(0, 'tools')
from pathlib import Path
LAB = Path(__file__).resolve().parents[1] / 'trials' / 'logic-fork'
DATA = __import__('json').loads((LAB / 'official.json').read_text())['examples']
import logic_checkpoint as lc
from logic_score import truth, score
tgt = truth(DATA[160]['input'])
r = lc.sample(lc.ids_for(160), 2400, LAB / 'budget-160-2400.json')
print(score(r, tgt))