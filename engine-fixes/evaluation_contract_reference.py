"""Pure reference helpers for the existing paired runner, not a publisher.
Inputs are ALREADY validated native receipts and official grader verdicts.
Never substitute this for research_gate.evidence/preflight/retained or adapter proofs.
"""
from collections import Counter
from math import comb
from hashlib import sha256

CORRECTNESS_WIN = 'candidate passed, base failed'


def confirmation_params(params, case_key, run_id):
    """Use a deterministic different seed for the reverse pair; freeze before running AB."""
    first = dict(params)
    seed = first.get('seed')
    if type(seed) is not int or not 1 <= seed <= 2**31 - 1:
        raise ValueError('effective first-pair seed must be explicit and supported')
    salt = sha256(f'{run_id}:{case_key}:confirm'.encode()).digest()
    second_seed = 1 + (int.from_bytes(salt[:8], 'little') % (2**31 - 2))
    if second_seed >= seed:
        second_seed += 1
    return first, dict(first, seed=second_seed)


def sign_test_one_sided(wins, losses):
    """Exact binomial tail on independent discordant *tasks* in a fixed complete panel."""
    if type(wins) is not int or type(losses) is not int or min(wins, losses) < 0:
        raise ValueError('counts')
    n = wins + losses
    return sum(comb(n,k) for k in range(wins,n+1)) / (2**n) if n else 1.0


def capability_screen(cases, pairs, *, source_family, min_wins=2):
    """Proposed narrow amendment to existing evaluate/publication_checks.
    Caller must independently check actual adapter proofs, ancestry, holdout provenance,
    reverse confirmations, input equality, fresh legs, official graders and local evidence.
    This returns readiness for existing publication checks, not publication itself.
    """
    if type(min_wins) is not int or min_wins < 2 or not source_family:
        raise ValueError('invalid criterion')
    by_id = {c['case']: c for c in cases}
    if len(by_id) != len(cases):
        raise ValueError('duplicate planned case ID')
    row_ids = [p['case'] for p in pairs]
    if len(set(row_ids)) != len(row_ids) or set(row_ids) != set(by_id):
        return {'eligible':False, 'reasons':['missing/duplicate/unplanned rows']}
    reasons=[]; won=[]; counted=Counter(); regression_count=0; observed_sources=set()
    for p in pairs:
        c=by_id[p['case']]; v=p['verdict']; counted[v]+=1
        regression=c.get('regression') is True; held=c.get('held_out') is True
        if regression == held:
            reasons.append(f"{p['case']}: exactly one class required")
        if bool(p.get('regression')) != regression or bool(p.get('held_out')) != held:
            reasons.append(f"{p['case']}: result/manifest class mismatch")
        if p.get('params',{}).get('reasoning_effort') != 'max':
            reasons.append(f"{p['case']}: wrong effort")
        if any(p.get(side,{}).get('cached') for side in ('base','candidate')):
            reasons.append(f"{p['case']}: cached leg")
        if regression:
            regression_count+=1
            if v!='tie': reasons.append(f"{p['case']}: retained/control did not both pass")
            continue
        if not held: continue
        source_id=c.get('source_group')
        if not source_id or source_id in observed_sources:
            reasons.append(f"{p['case']}: missing/repeated independent source group")
        observed_sources.add(source_id)
        if v not in ('win','tie','both_failed'):
            reasons.append(f"{p['case']}: blocked by {v}")
        if v=='win':
            if p.get('reason')!=CORRECTNESS_WIN or p.get('confirmation',{}).get('confirmed') is not True:
                reasons.append(f"{p['case']}: no confirmed correctness win")
            else: won.append((c,p))
    if not regression_count: reasons.append('missing controls/retained')
    if len(won)<min_wins: reasons.append('insufficient confirmed fresh wins')
    if not any(c.get('family')==source_family for c,p in won): reasons.append('missing source-family win')
    if not any(c.get('family') and c['family']!=source_family for c,p in won): reasons.append('missing cross-family win')
    if not any(c.get('driver',{}).get('id')=='pi_workspace' and not c.get('input',{}).get('resume_messages')
               and p.get('base',{}).get('pi_session') and p.get('candidate',{}).get('pi_session')
               and p['base']['pi_session']!=p['candidate']['pi_session'] for c,p in won):
        reasons.append('missing full fresh workspace win')
    return {'eligible':not reasons, 'reasons':reasons, 'counts':dict(counted),
            'confirmed_fresh_wins':len(won)}
