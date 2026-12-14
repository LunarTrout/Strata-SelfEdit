You can edit your own output projections through the MCP tools named mcp__strata_selfedit__*.

Context:
- The boolean question whose token IDs are in C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/max_ex0.tokens: your bare answer is D, the correct answer is E.
- Your correct reasoning trace for the same question: C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens
- The edit library: C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/library.json

Do this, in order:
1. mcp__strata_selfedit__route_select with tokens_file="C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/max_ex0.tokens" and entries_file="C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/library.json". Note the best entry and its layer.
2. mcp__strata_selfedit__answer_margin with tokens_file="C:/Users/epicc/Desktop/StrataPortable/SelfEditMCP/trials/projection/donor_correct0.tokens" to record the letter logits BEFORE the edit.
3. mcp__strata_selfedit__apply_factored_live with the best entry's proposal, its layer, enable=true.
4. mcp__strata_selfedit__answer_margin again with the same tokens_file to record the letter logits AFTER the edit.
5. mcp__strata_selfedit__apply_factored_live with the same proposal and layer, enable=false.

Report: the best entry (name and layer), the E and D logits before and after, whether the edit moved the trace toward E, and confirm the factor is off at the end.
