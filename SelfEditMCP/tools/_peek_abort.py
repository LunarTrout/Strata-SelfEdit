import json,pathlib
for tid in ('ea97ccb31629b2dfe1b211c0','5e32165d97a88e36f19623d6'):
    F=pathlib.Path('trials')/tid
    st=json.loads((F/'state.json').read_text(encoding='utf-8-sig'))
    print('==',tid)
    for k,v in st.items():
        s=json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v
        if 'error' in s.lower() or 'abort' in s.lower() or k in ('status','stop_reason','error'): print('  ',k,':',s[:400])
    lg=F/'runner.log'
    print('   runner.log bytes',lg.stat().st_size if lg.exists() else None)
