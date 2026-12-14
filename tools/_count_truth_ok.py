import sys
sys.path.insert(0, 'tools')
from logic_score import truth, data
fails = 0
for d in data:
    try:
        truth(d['input'])
    except AssertionError:
        fails += 1
print('n', len(data), 'ok', len(data) - fails, 'fail', fails)