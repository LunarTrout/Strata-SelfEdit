import pathlib
p=pathlib.Path('trials/logic-fork/traj320_analysis.md')
s=p.read_text(encoding='utf-8')
s=s.replace('execução','run').replace('по步ам','per step')
p.write_text(s,encoding='utf-8')
print(s[-700:])
