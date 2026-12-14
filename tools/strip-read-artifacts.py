"""Remove read-tool truncation banners accidentally appended to a doc."""
import re
import sys

path = sys.argv[1]
text = open(path, encoding='utf-8-sig').read()
before = len(text)
cleaned = re.sub(r'\n?\[Showing lines [^\]]*\]\n?', '\n', text)
open(path, 'w', encoding='utf-8').write(cleaned)
print('banners removed: %d; chars %d -> %d' % (len(re.findall(r'\[Showing lines ', text)), before, len(cleaned)))