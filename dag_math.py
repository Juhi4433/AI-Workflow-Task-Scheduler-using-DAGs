from collections import deque  # deque gives O(1) pops from the front (used as a queue)


# ---------------------------------------------------------------------------
# 1. IN-DEGREE
# ---------------------------------------------------------------------------
def in_degree(graph):
    """
    Compute the IN-DEGREE of every vertex.

    Definition: in-degree(v) = number of edges that point INTO v
                             = number of unfinished prerequisites of task v.
    A vertex with in-degree 0 has no prerequisites, so it can start immediately.

    Returns: dict {task: in-degree}.   Time: O(V + E)
    """
    # Start by assuming every task has 0 incoming edges.
    degree = {node: 0 for node in graph}

    # Visit every edge (node -> nxt) exactly once.
    for node in graph:
        for nxt in graph[node]:
            # Each edge adds 1 to the in-degree of its head (nxt).
            # .get(nxt, 0) handles tasks that appear only as a successor
            # and not as a key (e.g. when the AI output is incomplete).
            degree[nxt] = degree.get(nxt, 0) + 1
    return degree


# ---------------------------------------------------------------------------
# 2. CYCLE DETECTION  (Depth First Search)
# ---------------------------------------------------------------------------
def detect_cycle(graph):
    """
    Detect a directed cycle using DEPTH FIRST SEARCH (DFS).

    Each vertex is in one of three states:
        not in `state` -> WHITE : never visited
        state == 1     -> GREY  : on the current DFS path (still being explored)
        state == 2     -> BLACK : fully explored, all descendants finished

    Theorem used: a directed graph has a cycle  <=>  DFS finds a BACK EDGE,
    i.e. an edge from the current vertex to a GREY vertex (one of its own
    ancestors on the current path). That edge closes a loop.

    Returns: the cycle as a list, e.g. ['Y', 'Z', 'Y'], or None if acyclic.
    Time: O(V + E)
    """
    state = {}   # vertex -> 1 (grey) or 2 (black)
    path = []    # vertices on the current DFS path, in order (used to rebuild the cycle)

    def dfs(node):
        state[node] = 1          # mark GREY: we have entered this vertex
        path.append(node)        # it is now part of the current path

        for nxt in graph.get(node, []):
            # CASE 1: nxt is GREY -> BACK EDGE -> cycle found.
            if state.get(nxt) == 1:
                # path.index(nxt) is where the loop starts on our path.
                # Slicing from there drops vertices that merely lead INTO the
                # cycle but are not part of it. Appending nxt closes the loop.
                return path[path.index(nxt):] + [nxt]

            # CASE 2: nxt is WHITE (unvisited) -> explore it recursively.
            if nxt not in state:
                found = dfs(nxt)
                if found:        # a cycle was found deeper: pass it upward
                    return found
            # CASE 3: nxt is BLACK -> already fully explored, no cycle via it.

        path.pop()               # leaving this vertex: remove it from the path
        state[node] = 2          # mark BLACK: fully explored
        return None

    # The graph may be disconnected, so start DFS from every unvisited vertex.
    for node in list(graph):
        if node not in state:
            found = dfs(node)
            if found:
                return found
    return None


# ---------------------------------------------------------------------------
# 3. TOPOLOGICAL SORT  (Kahn's Algorithm)
# ---------------------------------------------------------------------------
def topological_sort(graph):
    """
    Produce a TOPOLOGICAL ORDER using KAHN'S ALGORITHM.

    Key fact: every non-empty DAG has at least one vertex with in-degree 0
    (proof idea: if every vertex had an incoming edge, we could walk backwards
    forever; with finitely many vertices we would repeat one, forming a cycle,
    contradicting acyclicity). This guarantees the algorithm can always start.

    Idea: repeatedly pick a vertex with in-degree 0, output it, then DELETE
    its outgoing edges (lower its successors' in-degree by 1).

    Returns: list of tasks in a valid execution order.
    If the graph has a cycle, the cycle's vertices never reach in-degree 0,
    so the returned list is SHORTER than the number of vertices.
    Time: O(V + E)
    """
    degree = in_degree(graph)

    # Queue starts with all tasks that are ready (no prerequisites).
    queue = deque(n for n in degree if degree[n] == 0)
    order = []

    while queue:
        node = queue.popleft()   # take a ready task
        order.append(node)       # schedule it

        # "Delete" the edges leaving `node`: its successors now wait for one
        # fewer prerequisite.
        for nxt in graph.get(node, []):
            degree[nxt] -= 1
            if degree[nxt] == 0:     # all prerequisites done -> now ready
                queue.append(nxt)
    return order


# ---------------------------------------------------------------------------
# 4. PARALLEL LEVELS  (Kahn's Algorithm in layers)
# ---------------------------------------------------------------------------
def parallel_levels(graph):
    """
    Group tasks into LEVELS (layers) of the DAG.

    Same as Kahn's algorithm, but instead of removing one vertex at a time we
    remove ALL currently-ready vertices together as one batch. Tasks in the
    same batch have no dependency on each other, so they can run IN PARALLEL.
    The number of batches = the length of the longest chain (in task count).

    Returns: list of lists, e.g. [['A', 'B'], ['C'], ['D']].   Time: O(V + E)
    """
    degree = in_degree(graph)

    # Level 0: every task with no prerequisites.
    current = [n for n in degree if degree[n] == 0]
    levels = []

    while current:
        levels.append(current)       # this whole batch can run simultaneously
        next_level = []

        # Remove all edges leaving this batch.
        for node in current:
            for nxt in graph.get(node, []):
                degree[nxt] -= 1
                # A task is added only when its in-degree hits exactly 0,
                # which happens once (when its LAST prerequisite is removed),
                # so no task is ever added twice.
                if degree[nxt] == 0:
                    next_level.append(nxt)
        current = next_level         # move on to the next batch
    return levels


# ---------------------------------------------------------------------------
# 5. CRITICAL PATH  (longest path in a DAG)
# ---------------------------------------------------------------------------
def critical_path(graph, durations):
    """
    Find the CRITICAL PATH: the longest path (by total duration) in the DAG.
    Its length is the minimum time to finish the whole project, even with
    unlimited parallel workers. Delaying any task on it delays the project.

    Method: dynamic programming over a topological order.
        finish[v] = max over all predecessors u of ( finish[u] ) + duration[v]
    Processing vertices in topological order guarantees finish[u] is final
    before we use it. (Longest path is NP-hard in general graphs, but easy in
    a DAG because there are no cycles.)

    Precondition: the graph has NO cycle (run detect_cycle first).

    Returns: (path as list, total time).   Time: O(V + E)
    """
    order = topological_sort(graph)
    if not order:
        return [], 0

    # Best-known finish time of each task: initially just its own duration
    # (default 1 if the AI gave no duration for it).
    finish = {n: durations.get(n, 1) for n in order}

    # prev[v] = the predecessor that gave v its best (longest) finish time.
    # It lets us rebuild the actual path afterwards.
    prev = {n: None for n in order}

    for node in order:                       # topological order
        for nxt in graph.get(node, []):
            # Finish time of nxt if it waits for `node`:
            candidate = finish[node] + durations.get(nxt, 1)
            # A task with several prerequisites must wait for the SLOWEST one,
            # so we keep the maximum.
            if candidate > finish[nxt]:
                finish[nxt] = candidate
                prev[nxt] = node

    # The critical path ends at the task with the largest finish time.
    end = max(finish, key=finish.get)
    total = finish[end]

    # Walk backwards through prev[] to rebuild the path, then reverse it.
    path = []
    while end is not None:
        path.append(end)
        end = prev[end]
    return path[::-1], total


# ---------------------------------------------------------------------------
# Self-test: run `python dag_math.py`
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    g = {"A": ["C"], "B": ["C"], "C": ["D"], "D": []}
    d = {"A": 2, "B": 3, "C": 1, "D": 4}
    print("In-degree :", in_degree(g))           # {'A': 0, 'B': 0, 'C': 2, 'D': 1}
    print("Order     :", topological_sort(g))    # ['A', 'B', 'C', 'D']
    print("Levels    :", parallel_levels(g))     # [['A', 'B'], ['C'], ['D']]
    print("Critical  :", critical_path(g, d))    # (['B', 'C', 'D'], 8)

    bad = {"X": ["Y"], "Y": ["Z"], "Z": ["Y"]}
    print("Cycle     :", detect_cycle(bad))      # ['Y', 'Z', 'Y']