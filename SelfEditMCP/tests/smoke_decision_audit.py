from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from decision_audit import classify
from audit_archive import literal_check
assert classify('[1,2]','[[1,2]]')=='missing_singleton_list'
assert classify('[[1]]','[1]')=='extra_singleton_list'
assert classify('[true]','[[1]]')=='different_json_unlocalized'
assert classify('{"a":1,"a":2}','[{"a":2}]')=='unresolved_encoding'
assert classify('[[1,3]]','[[1,2]]')=='different_json_unlocalized'
assert classify(None,'[]')=='missing_artifact'
assert classify('[ 1 ]','[1]')=='same_json'
code="v=json.loads(pathlib.Path('out').read_text())\nassert v==[[42]]"
assert literal_check(code)==('out','[[42]]')
for problem in [code.replace('[[42]]','fn()'),code.replace('==','!='),code.replace('assert','v=[]\nassert')]:
    try:literal_check(problem)
    except ValueError:continue
    raise AssertionError('unsupported grader')
print('PASS structural diagnosis / no execution')

