"""Independent oracle for A1 mechanism: global-order realizability of adjective-order options.

Given options as attribute sequences, an option is realizable by a single global order iff its
adjacent pairs impose no cycle. Two options are jointly realizable iff the union of their adjacent
constraints is acyclic. This is the independent check for the A1 hypothesis (a reversible edit that
makes the model commit to the globally-realizable option). CPU only.
"""
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def constraints(seq):
    # adjacent pairs seq[i] < seq[i+1]  => edge seq[i] -> seq[i+1] (must come before)
    return list(zip(seq, seq[1:]))


def realizable(seqs):
    edges = []
    for s in seqs:
        edges += constraints(s)
    # build graph, detect cycle
    graph = {}
    nodes = set()
    for a, b in edges:
        graph.setdefault(a, []).append(b)
        nodes.add(a); nodes.add(b)
    state = {}  # 0 unvisited, 1 in-stack, 2 done
    def dfs(u):
        state[u] = 1
        for v in graph.get(u, []):
            if state.get(v, 0) == 1:
                return True  # cycle -> unrealizable
            if state.get(v, 0) == 0 and dfs(v):
                return True
        state[u] = 2
        return False
    for n in nodes:
        if state.get(n, 0) == 0 and dfs(n):
            return False
    return True


# Attribute orders for options B and C from the A1 mechanism card.
OPT_B = ["shape", "size", "origin", "material", "age", "color"]
OPT_C = ["purpose", "origin", "material", "age", "color", "shape", "size"]

print("B alone realizable:", realizable([OPT_B]), "(expect True)")
print("C alone realizable:", realizable([OPT_C]), "(expect True)")
print("B+C jointly realizable:", realizable([OPT_B, OPT_C]), "(expect False: B needs size<origin, C needs origin<size)")