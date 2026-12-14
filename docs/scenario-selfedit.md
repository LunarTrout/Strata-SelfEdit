Self-improvement run. The engine on 127.0.0.1:8082 is the model you are (Qwen4 35B). The MCP server `strata_selfedit` is reachable only through codemode: in a codemode script call `tools.mcp__strata_selfedit__<tool>({...})` and `return` the result. Do not use powershell or bash.

Context: on the boolean question whose token IDs are in
C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/max_ex0.tokens
your bare answer is D, the correct answer is E. Your correct reasoning trace is in
C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens
The edit library is C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/library.json

Run these five codemode scripts in order and report each result:

1. const sel = await tools.mcp__strata_selfedit__route_select({tokens_file: "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/max_ex0.tokens", entries_file: "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/library.json"}); return sel;
2. const before = await tools.mcp__strata_selfedit__answer_margin({tokens_file: "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens"}); return before;
3. Take sel.best.proposal and sel.best.layer from step 1, then: const on = await tools.mcp__strata_selfedit__apply_factored_live({proposal: sel.best.proposal, layer: sel.best.layer, enable: true}); return on;
4. const after = await tools.mcp__strata_selfedit__answer_margin({tokens_file: "C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens"}); return after;
5. const off = await tools.mcp__strata_selfedit__apply_factored_live({proposal: sel.best.proposal, layer: sel.best.layer, enable: false}); return off;

You may keep values across scripts with store("best", sel.best) and load("best"). Report concisely: the best entry (name, layer), the E and D logits before and after, whether the edit moved the trace toward E, and the final state (factor off).
