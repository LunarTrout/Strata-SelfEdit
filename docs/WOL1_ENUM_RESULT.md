# WOL-1 independent boolean enumeration — compact verifiable result (CPU, no oracle)

Method: CSP propagation over all web_of_lies statements (`tools/wol1_enum2.py`, `tools/wol1_synth_unknown.py`). Given fact Tamika=T; Raymond NOT assumed from oracle.

## Real dev case bbeh-hard/web_of_lies-1
- 65536 consistent assignments (16 people remain free), but the asked triple is UNIQUE:
  Sherrie=`no`, Raymond=`yes`, Leda=`no` (joint = only `(no,yes,no)`).
- Raymond=yes is DERIVED from constraints (Vina↔Raymond, Kandi↔count(Willian,Orin,Melinda), …), not substituted.
- => Hypothesis of `dc1f5f1` CONFIRMED: Sherrie=no is determinable via multi-hop propagation; the wrong traces (`yes`/`unknown`) are propagation failures, not genuine ambiguity.

## web_of_lies family determinability map (both cases)
- web_of_lies-0 (location-based, `tools/wol0_enum.py`): 1 consistent assignment; asked triple UNIQUE `(no,no,no)` = target. Fully determined.
- web_of_lies-1: 65536 assignments (16 free people); asked triple UNIQUE `(no,yes,no)` = target.
- => BOTH dev cases are fully logical/determinable; neither admits genuine unknown. Confirms FAIL is a propagation failure, and WOL0 is not unknown-protection. (Fixed a FIXED-var propagation bug that briefly yielded a spurious 2nd wol0 model.)

## Available ternary dev-case with true unknown
- NONE in bbeh-hard: web_of_lies-1 is fully determined (above); web_of_lies-0 is binary yes/no (no unknown option). WOL0 without unknown is not such protection.

## Synthetic DEV counterexample (same logic, anchor removed)
Sherrie'↔count(Vina',Mike',Oswin')==1; Mike'/Oswin' opposite; Vina'↔Raymond'; Raymond' UNANCHORED.
- 4 consistent assignments; Sherrie' ∈ {no, yes} => genuinely UNKNOWN.
- Two models with OPPOSITE Sherrie':
  - M1: Mike=T, Oswin=L, Raymond=T, Vina=T, Sherrie=L(no).
  - M2: Mike=T, Oswin=L, Raymond=L, Vina=L, Sherrie=T(yes).

## OFF-trace confirmation (existing data, no GPU)
- trials/2d90f4c7…/web_of_lies-1.base.json → `<yes, yes, no>`: Sherrie wrong (yes vs no), Raymond correct, Leda correct.
- trials/5cd02fc7…/web_of_lies-1.base.json → `<yes, no, no>`: Sherrie wrong, Raymond wrong, Leda correct.
- Both independent runs fail Sherrie (forced `no` by enumeration) => propagation-failure locus is stable; strengthens the L23-propagation hypothesis target.
- EXACT error type (reasoning of 2d90f4c7): model writes "Vina = yes … Mike/Oswin: exactly one true. So among Vina(T), Mike, Oswin: exactly one true -> Sherrie's statement is true. Yes." But Vina=T AND exactly-one-of-{Mike,Oswin}=T gives count = 1+1 = 2, not 1 => Sherrie's "exactly one" is FALSE => Sherrie=no. The failure is a cardinality SUMMATION error in multi-hop propagation (Vina not added to the Mike/Oswin pair) — precisely what an L23 attn_output propagation edit should correct.

## Mechanism distinction (offline demonstration)
Anchored chain (WOL-1) -> definite answer (no); unanchored identical chain -> must remain unknown. A rank-1 L23 edit that amplifies propagation is safe only if it does NOT force a definite value in the unanchored case. Empirical confirmation still needs direction/alpha (valid origin for y), but the logical distinction is now established on CPU.