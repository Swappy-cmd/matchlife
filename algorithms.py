"""From-scratch bipartite maximum matching via unit-capacity max flow."""
from collections import deque
from time import perf_counter

def greedy(recipients, donors, edges):
    free = {d["id"] for d in donors}; match = {}
    for r in recipients:
        for d in donors:
            if d["id"] in free and (r["id"], d["id"]) in edges:
                match[r["id"]] = d["id"]; free.remove(d["id"]); break
    return {"matching": match, "size": len(match), "augmenting_paths": 0,
            "edge_visits": 0, "runtime_ms": 0.0}

def _maxflow(recipients, donors, edges, search):
    t0 = perf_counter()
    rs = [r["id"] for r in recipients]; ds = [d["id"] for d in donors]
    source, sink = "S", "T"; adj = {v: [] for v in [source, sink, *rs, *ds]}
    cap = {}
    def add(a, b):
        adj[a].append(b); adj[b].append(a); cap[a,b] = 1; cap[b,a] = 0
    for r in rs: add(source, r)
    for r, d in edges:
        if r in adj and d in adj: add(r, d)
    for d in ds: add(d, sink)
    paths = visits = flow = 0
    while True:
        parent = {source: None}; frontier = deque([source])
        while frontier and sink not in parent:
            u = frontier.popleft() if search == "bfs" else frontier.pop()
            for v in adj[u]:
                visits += 1
                if v not in parent and cap[u,v] > 0:
                    parent[v] = u; frontier.append(v)
                    if search == "dfs" and v == sink: break
        if sink not in parent: break
        v = sink
        while v != source:
            u = parent[v]; cap[u,v] -= 1; cap[v,u] += 1; v = u
        flow += 1; paths += 1
    matching = {}
    for r in rs:
        for d in ds:
            if (r,d) in cap and cap[r,d] == 0: matching[r] = d
    return {"matching": matching, "size": flow, "augmenting_paths": paths,
            "edge_visits": visits, "runtime_ms": (perf_counter()-t0)*1000}

def ford_fulkerson(recipients, donors, edges): return _maxflow(recipients, donors, edges, "dfs")
def edmonds_karp(recipients, donors, edges): return _maxflow(recipients, donors, edges, "bfs")

def brute_force_size(recipients, donors, edges):
    """Exponential oracle intended only for tiny test graphs."""
    best = 0; d_ids = [d["id"] for d in donors]
    def visit(i, used, count):
        nonlocal best
        if i == len(recipients): best = max(best, count); return
        if count + len(recipients)-i <= best: return
        visit(i+1, used, count)
        rid = recipients[i]["id"]
        for did in d_ids:
            if did not in used and (rid,did) in edges: visit(i+1, used|{did}, count+1)
    visit(0, set(), 0); return best

def valid_matching(result, recipients, donors, edges):
    m = result["matching"]
    return (len(m) == result["size"] and len(set(m.values())) == len(m)
            and all((r,d) in edges for r,d in m.items())
            and set(m) <= {r["id"] for r in recipients}
            and set(m.values()) <= {d["id"] for d in donors})
