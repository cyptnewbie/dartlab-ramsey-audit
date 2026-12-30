"""Independent audit of DartLab Genome ramsey.ramsey (v0.1.0-preview).

Oracle: brute-force over ALL labelled 2-colourings (no symmetry assumption),
plus a pruned backtracking counter that extends to n=7,8 where the engine
refuses input. Deterministic, stdlib only.
"""
import json, sys, time
from itertools import combinations
sys.path.insert(0, "/home/hatch/workspace/poidh/dartlab-repo/engines/six-engine-preview")
from ramsey import ramsey

def triangles(n):
    edges = list(combinations(range(n), 2))
    idx = {e: i for i, e in enumerate(edges)}
    tris = [sum(1 << idx[e] for e in combinations(t, 2)) for t in combinations(range(n), 3)]
    return edges, tris

def valid(mask, tris):
    return all((mask & t) not in (0, t) for t in tris)

def brute_count(n):
    edges, tris = triangles(n)
    total = 1 << len(edges)
    cnt = sum(1 for m in range(total) if valid(m, tris))
    cnt_even = sum(1 for m in range(0, total, 2) if valid(m, tris))
    return total, cnt, cnt_even

def backtrack_count(n):
    """Count labelled valid colourings with mono-triangle pruning."""
    edges, tris = triangles(n)
    # triangles completed by each edge index (highest edge in triangle)
    by_last = {}
    for t in tris:
        last = t.bit_length() - 1
        by_last.setdefault(last, []).append(t)
    count = 0
    def rec(i, mask):
        nonlocal count
        if i == len(edges):
            count += 1
            return
        for bit in (0, 1):
            m = mask | (bit << i)
            ok = True
            for t in by_last.get(i, ()):  # only triangles whose last edge is i can newly complete
                if (m & t) in (0, t):
                    # need all 3 edges assigned: last edge index = i, others < i by construction? verify
                    others = [j for j in range(len(edges)) if (t >> j) & 1 and j != i]
                    if all(j < i for j in others):
                        ok = False
                        break
            if ok:
                rec(i + 1, m)
    rec(0, 0)
    return count

out = {"engine": {}, "oracle": {}, "extension": {}, "input_contract": {}}
for n in range(3, 7):
    t0 = time.perf_counter()
    r = ramsey({"nodes": n})
    dt = time.perf_counter() - t0
    edges, tris = triangles(n)
    idx = {e: i for i, e in enumerate(edges)}
    wmask = sum(1 << idx[tuple(e)] for e in r["red_edges"])
    out["engine"][n] = {**r, "seconds": round(dt, 6),
                        "witness_valid_oracle": valid(wmask, tris) if r["red_edges"] else None}
    total, cnt, cnt_even = brute_count(n)
    out["oracle"][n] = {"labelled_colourings": total, "valid_labelled": cnt,
                        "valid_modulo_reversal_even_masks": cnt_even,
                        "symmetry_factor_exactly_2": cnt == 2 * cnt_even}
for n in (7, 8):
    t0 = time.perf_counter()
    c = backtrack_count(n)
    out["extension"][n] = {"valid_labelled_backtracking": c,
                           "seconds": round(time.perf_counter() - t0, 3),
                           "engine": "refuses (cap 6)"}
for label, payload in [("n=2", {"nodes": 2}), ("n=7", {"nodes": 7}),
                       ("bool", {"nodes": True}), ("float", {"nodes": 5.0}),
                       ("str", {"nodes": "5"}), ("missing", {}),
                       ("extra_key", {"nodes": 5, "surprise": 1}),
                       ("non_dict", [5])]:
    try:
        out["input_contract"][label] = {"result": ramsey(payload)}
    except Exception as e:
        out["input_contract"][label] = {"error": f"{type(e).__name__}: {e}"}
print(json.dumps(out, indent=1))
json.dump(out, open("/home/hatch/workspace/poidh/1617-dartlab/results1617.json", "w"), indent=1)
