import copy
import unittest
from evaluation_contract_reference import *


def fixture():
    cases=[]; pairs=[]
    for i, (family, role, v) in enumerate([('BBEH','held','win'),('ARC','held','win'),('BBEH','held','both_failed'),('ARC','held','both_failed'),('BBEH','reg','tie')]):
        cid=str(i); held=role=='held'; reg=not held
        cases.append(dict(case=cid,family=family,held_out=held,regression=reg,source_group='task'+cid,
                          driver={'id':'pi_workspace' if i==1 else 'prompt'},input={}))
        pairs.append(dict(case=cid,held_out=held,regression=reg,verdict=v,params={'reasoning_effort':'max'},
                          base={'pi_session':'base'+cid},candidate={'pi_session':'cand'+cid},
                          reason=CORRECTNESS_WIN if v=='win' else '',confirmation={'confirmed':v=='win'}))
    return cases,pairs

class ContractTests(unittest.TestCase):
    def test_allowed_heldout_failure(self):
        c,p=fixture();self.assertTrue(capability_screen(c,p,source_family='BBEH')['eligible'])
    def test_every_forbidden_verdict(self):
        c,p=fixture()
        for idx,v in [(4,'both_failed'),(4,'loss'),(2,'loss'),(2,'invalid'),(2,'budget_wall'),(2,'error'),(2,'unconfirmed')]:
            q=copy.deepcopy(p);q[idx]['verdict']=v
            self.assertFalse(capability_screen(c,q,source_family='BBEH')['eligible'],(idx,v))
    def test_unconfirmed_or_cost_win(self):
        c,p=fixture();p[0]['confirmation']['confirmed']=False
        self.assertFalse(capability_screen(c,p,source_family='BBEH')['eligible'])
        c,p=fixture();p[0]['reason']='both correct, fewer tokens'
        self.assertFalse(capability_screen(c,p,source_family='BBEH')['eligible'])
    def test_missing_transfer_workspace_or_complete_panel(self):
        c,p=fixture();c[1]['family']='BBEH'
        self.assertFalse(capability_screen(c,p,source_family='BBEH')['eligible'])
        c,p=fixture();c[1]['input']['resume_messages']=[{}]
        self.assertFalse(capability_screen(c,p,source_family='BBEH')['eligible'])
        c,p=fixture();self.assertFalse(capability_screen(c,p[:-1],source_family='BBEH')['eligible'])
    def test_seed_and_sign(self):
        for seed in [1,42,2**31-1]:
            a,b=confirmation_params({'seed':seed,'temperature':1.},'key','run')
            self.assertNotEqual(a['seed'],b['seed']);self.assertTrue(1<=b['seed']<=2**31-1)
            self.assertEqual(a['temperature'],b['temperature'])
            self.assertEqual((a,b),confirmation_params({'seed':seed,'temperature':1.},'key','run'))
        self.assertEqual(sign_test_one_sided(5,0),.03125)
        self.assertEqual(sign_test_one_sided(2,0),.25)

if __name__=='__main__': unittest.main()
