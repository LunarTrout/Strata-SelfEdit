"""Archive scan: tasks where the model produced DIFFERENT answer content across repeats (substantive contrast).

For each trial we read per-leg files (workspace) and the verdicts from result.json. Groups by task content
hash, then reports groups whose answers differ in normalised form, distinguishing them from vacuous
nesting/format-only differences. Local criterion applicability is reported per leg.
"""
import glob, json, sys
from collections import defaultdict


def flatten(g):
    while isinstance(g[0], list):
        g = [c for row in g for c in row]
    return g


def main(limit=40):
    found = []
    for rj in sorted(glob.glob('trials/*/result.json')):
        tid = rj.split('\\')[0].split('/')[-1]
        try:
            d = json.load(open(rj, encoding='utf-8-sig'))
        except Exception:
            continue
        verdicts = {}
        for e in (d.get('baseline') or []) + (d.get('pairs') or []):
            if isinstance(e, dict) and 'case' in e:
                graders = e.get('base_graders') or e.get('graders') or []
                if graders:
                    verdicts[e['case']] = bool(all(g.get('passed') for g in graders))
        tasks = defaultdict(list)
        for f in glob.glob('trials/%s/*.json' % tid):
            try:
                leg = json.load(open(f, encoding='utf-8-sig'))
            except Exception:
                continue
            files = leg.get('files') or {}
            if 'task.json' not in files:
                continue
            case = f.split('\\')[-1].split('/')[-1].rsplit('.base', 1)[0]
            key = files['task.json'][:2000]
            ans = files.get('answer.json')
            tasks[key].append((case, ans))
        for key, legs in tasks.items():
            answers = {a for _, a in legs if a}
            if len(answers) >= 2:
                norm = set()
                for a in answers:
                    try:
                        norm.add(tuple(flatten(json.loads(a))))
                    except Exception:
                        norm.add(a.strip())
                if len(norm) >= 2:
                    found.append(dict(trial=tid, legs=[c for c, _ in legs], distinct_answers=len(norm),
                                      verdicts={c: verdicts.get(c) for c, _ in legs}))
    print('substantive groups:', len(found))
    for g in found[:limit]:
        print(g)


if __name__ == '__main__':
    main()