"""Local criterion for one grid-transformation episode (verifier-derived, no gold in the prompt).

Rule induction uses TRAIN pairs only: for every mark cell of symbol s we record the offset->value changes
it produces in its neighbourhood. Acceptance check is train_fit == 1.0 on all train pairs before any
leg is compared; if the rule cannot reproduce the training pairs, the metric is not used at all.
"""
import json
import sys
from collections import Counter, defaultdict


def infer_offsets(trains):
    """symbol -> Counter{(dx,dy): value} over neighbourhood changes, plus the mark's own fate."""
    per = defaultdict(lambda: defaultdict(Counter))
    mark_fate = defaultdict(Counter)
    unchanged_neighbour = defaultdict(int)
    for pair in trains:
        src, dst = pair['input'], pair['output']
        n = len(src)
        # ragged or differently shaped grids are outside this class; skip them instead of guessing
        if len(dst) != n or any(len(r) != n for r in src + dst):
            continue
        for y in range(n):
            for x in range(n):
                s = src[y][x]
                if not s:
                    continue
                mark_fate[s][dst[y][x]] += 1
                for dy in range(-3, 4):
                    for dx in range(-3, 4):
                        yy, xx = y + dy, x + dx
                        if not (0 <= yy < n and 0 <= xx < n):
                            continue
                        before, after = src[yy][xx], dst[yy][xx]
                        if before == after:
                            unchanged_neighbour[(s, dx, dy)] += 1
                        elif after != before:
                            per[s][(dx, dy)][after] += 1
    return per, mark_fate, unchanged_neighbour


def apply_rule(grid, per, mark_fate, unchanged_neighbour):
    n = len(grid)
    out = [row[:] for row in grid]
    for y in range(n):
        for x in range(n):
            s = grid[y][x]
            if not s:
                continue
            fate = mark_fate.get(s)
            if fate:
                out[y][x] = max(fate.items(), key=lambda kv: (kv[1], -kv[0]))[0]
            # only unit offsets that are supported by at least two observations for this symbol
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    votes = per.get(s, {}).get((dx, dy))
                    if not votes or sum(votes.values()) < 2:
                        continue
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < n and 0 <= xx < n:
                        out[yy][xx] = max(votes.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    return out


def score(path):
    d = json.load(open(path, encoding='utf-8-sig'))
    files = d['files']
    task = json.loads(files['task.json'])
    if 'train' not in task or not task.get('test'):
        return dict(rule_reproduces_all_train=False, train_fit=None, test_match=None, cells=None)
    trains, test = task['train'], task['test'][0]['input']
    square = [p for p in trains if len(p['input']) == len(p['input'][0]) and len(p['output']) == len(p['input'])]
    per, fate, unchanged = infer_offsets(square)
    fits = sum(1 for p in square if apply_rule(p['input'], per, fate, unchanged) == p['output'])
    train_fit = round(fits / max(len(square), 1), 4)
    if len(test) != len(test[0]):
        return dict(rule_reproduces_all_train=False, train_fit=train_fit, test_match=None, cells=len(test))
    predicted = apply_rule(test, per, fate, unchanged)
    written = json.loads(files['answer.json']) if 'answer.json' in files else None
    match = None
    if written is not None:
        # the grader's accepted nesting differs between legs; normalise shape before comparing content
        def flatten(g):
            while isinstance(g[0], list):
                g = [c for row in g for c in row]
            return g
        written = flatten(written)
        flat_p, flat_w = [c for r in predicted for c in r], flatten(written)
        match = round(sum(1 for a, b in zip(flat_p, flat_w) if a == b) / len(flat_p), 4)
    return dict(rule_reproduces_all_train=(train_fit == 1.0), train_fit=train_fit, test_match=match, cells=len(test[0]))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p.split('\\')[-2], p.split('\\')[-1], score(p))