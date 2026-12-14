import pathlib

text = """
## Closed lines this session

Pair L27 with L35 at 0.05 produced one win whose leg differed from the parent by a single cell while
the other leg stayed identical, and repeating it with another mixture returned two ties. Earlier arms
of the same family gave two wins, a win plus a loss and a flat result, so no stable content repair was
established. Every remaining shape, pair type and magnitude tried on the three usable goals ended inert
or harmful.
"""

path = pathlib.Path('docs/HANDOFF-NIGHT-2026-12-12.md')
body = path.read_text(encoding='utf-8')
if 'Closed lines this session' in body:
    print('already present')
else:
    path.write_text(body.rstrip() + text, encoding='utf-8')
    print('appended')