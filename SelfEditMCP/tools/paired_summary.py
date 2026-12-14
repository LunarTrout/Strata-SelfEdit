"""Descriptive within-probe comparisons, never final accuracy."""
from step_signal import *
def summarize_indices(indices):
    counts={}
    estimates=[]
    for i in indices:
        folder=D/f'paired-{i}-L31'
        report=json.loads((folder/'report.json').read_text())
        estimates.append(report)
        for rep in [0,1]:
            for col,side in enumerate(['good','bad']):
                job=json.loads((folder/f'{side}-{rep}.job').read_text())
                out=Path(job['result_path']).parent
                for arm,mat in report['scores'].items():
                    row=counts.setdefault(arm,dict(forced=[0,0],literal=[0,0],other=[0,0]))
                    y,sy,n,sn=labels()
                    winner=int(np.fromfile(next(out.glob('*-' + arm + '.logits')),'<f4').argmax())
                    row['forced'][rep]+=int(mat[rep][col]*(1 if side=='good' else -1)>0)
                    row['literal'][rep]+=int(winner in ([y,sy] if side=='good' else [n,sn]))
                    row['other'][rep]+=int(winner not in [y,sy,n,sn])
    return dict(indices=indices,observations_per_order=len(indices)*2,counts=counts,
                physical=sum(r['physical_checks'] for r in estimates),
                worst_error=max(r['max_relative_error'] for r in estimates),
                passes=sum(r['passes_local_screen'] for r in estimates))
if __name__=='__main__':
    data=dict(pilot=summarize_indices([66]),followup=summarize_indices([60,65,68]))
    (D/'paired-summary.json').write_text(json.dumps(data,indent=2))
    print(data)
