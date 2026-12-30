"""Matched-baseline agent-lab evaluation (POIDH base/1618).

Task given to the agent: produce a triangle-free 2-colouring witness for K_n
(n=3,4,5) and decide existence for n=6.
Baseline (no Genome): seeded uniform random colouring sampling, budget B tries.
Genome arm: one ramsey.ramsey call. Same validity oracle for both arms.
Then a multi-engine workflow: connectivity of the red witness graph +
M/M/1 model of the search-as-queue, documenting integration seams.
"""
import json, random, sys, time
from itertools import combinations
sys.path.insert(0, "/home/hatch/workspace/poidh/dartlab-repo/engines/six-engine-preview")
from ramsey import ramsey
from connectivity import graph
from queue_mm1 import queue

def valid(mask, n):
    edges = list(combinations(range(n), 2)); idx = {e: i for i, e in enumerate(edges)}
    for t in combinations(range(n), 3):
        bits = [ (mask >> idx[tuple(sorted(e))]) & 1 for e in combinations(t, 2)]
        if sum(bits) in (0, 3):
            return False
    return True

out = {"matched_baseline": {}, "workflow": {}}
BUDGETS = [10, 100, 1000]
for n in (3, 4, 5, 6):
    m = n * (n - 1) // 2
    rng = random.Random(20261219 + n)
    trials_to_first = None
    successes = 0
    TRIALS = 20000
    for i in range(1, TRIALS + 1):
        if valid(rng.getrandbits(m), n):
            successes += 1
            if trials_to_first is None:
                trials_to_first = i
    t0 = time.perf_counter(); r = ramsey({"nodes": n}); dt = time.perf_counter() - t0
    out["matched_baseline"][n] = {
        "random_trials": TRIALS, "random_successes": successes,
        "random_success_rate": successes / TRIALS,
        "random_trials_to_first_success": trials_to_first,
        "baseline_success_within_budget": {b: (trials_to_first is not None and trials_to_first <= b) for b in BUDGETS},
        "genome_status": r["status"], "genome_calls": 1,
        "genome_colourings_examined": r["colourings_examined"],
        "genome_seconds": round(dt, 6),
        "genome_decision_correct": (r["status"] == "COUNTEREXAMPLE") == (n < 6),
    }

# Multi-engine workflow on the n=5 witness
r5 = ramsey({"nodes": 5})
red = [tuple(e) for e in r5["red_edges"]]
all_edges = list(combinations(range(5), 2))
blue = [e for e in all_edges if e not in red]
out["workflow"]["witness_red_edges"] = r5["red_edges"]
out["workflow"]["red_connectivity"] = graph({"nodes": 5, "edges": [list(e) for e in red]})
out["workflow"]["blue_connectivity"] = graph({"nodes": 5, "edges": [list(e) for e in blue]})
# Search-as-queue: colourings examined as arrivals vs oracle check rate (illustrative, labelled as such)
out["workflow"]["queue_model_illustrative"] = queue({"arrival_rate": 111, "service_rate": 200})
out["workflow"]["integration_notes"] = [
    "ramsey returns red_edges as list-of-lists; connectivity.graph accepts that shape directly (no adapter).",
    "ramsey has no s,t parameters: asymmetric Ramsey questions cannot be posed to the engine at all.",
    "colourings_examined counts even masks only (modulo colour reversal); an agent comparing it to 2^(n choose 2) will under-report search effort by exactly 2x.",
]
print(json.dumps(out, indent=1))
json.dump(out, open("/home/hatch/workspace/poidh/1618-dartlab/results1618.json", "w"), indent=1)
