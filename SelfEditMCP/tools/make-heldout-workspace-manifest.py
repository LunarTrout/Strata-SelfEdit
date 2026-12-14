"""Workspace package with one dev case and one development repeat, checkpoints enabled."""
import json
from pathlib import Path

src = json.loads(Path('trials/manifests/2048-move-workspace-replica.json').read_text(encoding='utf-8'))
case = src['groups'][0]['cases'][0]

held = json.loads(json.dumps(case))
held['id'] = 'regression-2048-move-ws-repeat'
held['held_out'] = False
held['note'] = 'development replay of the dev case; same task and oracle, different case key'
held['regression'] = False
dev = json.loads(json.dumps(case))
dev['held_out'] = False
dev['regression'] = False

for c in (dev, held):
    c['driver'] = {'id': 'pi_workspace', 'version': '1'}

manifest = {'name': 'repeat-workspace-2', 'promotion': 'diagnostic', 'reasoning_effort': 'max',
            'budget': {'max_total_tokens': 260000},
            'groups': [{'id': 'g0', 'cases': [dev, held]}]}
out = Path('trials/manifests/repeat-workspace-2.json')
out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
print('wrote', out, [c['id'] for c in manifest['groups'][0]['cases']],
      'capture_checkpoints' in json.dumps(manifest))