import pathlib,re
for tag in ('fail','pass'):
    raw=pathlib.Path('trials/tokens/pair320-%s.tokens'%tag).read_text(encoding='utf-8-sig')
    nums=[int(x) for x in re.findall(r'\d+',raw)]
    dst=pathlib.Path('trials/tokens/pair320-%s.csv'%tag); dst.write_text(','.join(map(str,nums)),encoding='utf-8')
    print(tag,'count',len(nums),'head',nums[:6],'tail',nums[-4:],'bytes',dst.stat().st_size)
