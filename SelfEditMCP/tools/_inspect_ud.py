import json, glob
p = glob.glob('adapters/0203a063*.json')[0]
d = json.load(open(p))
ud = d['unit_direction']
print('output_dim', d.get('output_dim'), 'ud len', len(ud), 'elem0', ud[0], 'elem_type', type(ud[0]).__name__)
print('tensor', d.get('tensor'), 'format', d.get('format'))