import pathlib

text = """
## Evolution library state after this session

Leader remains bare and no local survivor was produced across roughly twenty attempts on two
sourced goals. Every magnitude of fitted direction between 0.02 and 0.25, in both blend and ridge
form, on attention and recurrent sites, ended as flat or harmful; the two apparent wins differed only
in how the answer was wrapped while the computed grid stayed identical, and an exact repeat turned one
of them into a loss. One goal is deterministically wrong across all repetitions, so a projection edit
cannot move its computation, and offline judgement of a shift is impossible without the reference.
"""

path = pathlib.Path('docs/HANDOFF-NIGHT-2026-12-12.md')
body = path.read_text(encoding='utf-8')
if 'Evolution library state' in body:
    print('section already present')
else:
    path.write_text(body.rstrip() + text, encoding='utf-8')
    print('appended')