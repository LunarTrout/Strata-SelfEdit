import sys
sys.path.insert(0, 'tools')
from logic_score import truth, data
OK = []
for i, d in enumerate(data):
    try:
        truth(d['input'])
        OK.append(i)
    except AssertionError:
        pass
print('OK', OK[:40])