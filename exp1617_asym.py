"""Asymmetric Ramsey extension the engine cannot express: R(3,4)=9.
Backtracking search for a 2-colouring of K_n with no red K_s and no blue K_t.
Deterministic edge order, prune as soon as a forbidden clique completes.
"""
import json, time
from itertools import combinations

def search(n, s, t):
    edges = list(combinations(range(n), 2))
    idx = {e: i for i, e in enumerate(edges)}
    red_cliques = [sum(1 << idx[e] for e in combinations(c, 2)) for c in combinations(range(n), s)]
    blue_cliques = [sum(1 << idx[e] for e in combinations(c, 2)) for c in combinations(range(n), t)]
    # cliques whose highest edge index == i can only complete at step i
    by_last = {}
    for c in red_cliques:
        by_last.setdefault(c.bit_length() - 1, []).append(("red", c))
    for c in blue_cliques:
        by_last.setdefault(c.bit_length() - 1, []).append(("blue", c))
    nodes = 0
    solution = None
    def rec(i, mask):
        nonlocal nodes, solution
        if solution is not None:
            return True
        nodes += 1
        if i == len(edges):
            solution = mask
            return True
        for bit in (0, 1):
            m = mask | (bit << i)
            ok = True
            for colour, c in by_last.get(i, ()):
                if colour == "red" and (m & c) == c:
                    ok = False; break
                if colour == "blue" and (m & c) == 0:
                    # blue clique complete only if all its edges assigned; highest is i, rest < i? not guaranteed
                    others = [j for j in range(len(edges)) if (c >> j) & 1 and j != i]
                    if all(j < i for j in others):
                        ok = False; break
            if ok and rec(i + 1, m):
                return True
        return False
    t0 = time.perf_counter()
    found = rec(0, 0)
    dt = time.perf_counter() - t0
    red = [list(edges[i]) for i in range(len(edges)) if solution is not None and (solution >> i) & 1]
    return {"n": n, "s": s, "t": t, "found": found, "red_edges": red,
            "search_nodes": nodes, "seconds": round(dt, 3)}

out = [search(8, 3, 4), search(9, 3, 4)]
print(json.dumps(out, indent=1))
json.dump(out, open("/home/hatch/workspace/poidh/1617-dartlab/results1617_asym.json", "w"), indent=1)
