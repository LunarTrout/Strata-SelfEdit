import pathlib

text = """
## Closing note on sites and magnitudes

Every site and magnitude tried across the three usable goals ended flat, harmful or as a win that
did not survive a change of mixture. One pair did show a content level change in a single cell, and a
later mixture turned that into a loss, so nothing general follows from it. Further generations need new
evidence about which failure mode is being targeted rather than another dose.
"""

path = pathlib.Path('docs/HANDOFF-NIGHT-2026-12-12.md')
body = path.read_text(encoding='utf-8')
if 'Closing note on sites' in body:
    print('already present')
else:
    path.write_text(body.rstrip() + text, encoding='utf-8')
    print('appended', len(body.splitlines()))