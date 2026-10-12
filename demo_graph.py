"""
demo_graphs.py - Hardcoded sample workflows (no API key or internet needed).

Each demo is a dict with two parts:
    "graph"     : adjacency list {task: [tasks that depend on it]}
                  an edge A -> B means "A must finish before B starts"
    "durations" : {task: time in days}

Two demos are provided so both outcomes of the math can be shown live:
    VALID_DEMO : a proper DAG       -> schedulable
    CYCLE_DEMO : contains a loop    -> must be rejected by detect_cycle()
"""

# ---------------------------------------------------------------------------
# DEMO 1: a valid DAG (a small software project)
# Designed so that:
#   - several tasks run in parallel (shows parallel_levels)
#   - two routes compete (UI vs backend), so the critical path is meaningful
# ---------------------------------------------------------------------------
VALID_DEMO = {
    "graph": {
        "Define requirements": ["Design UI", "Design database"],
        "Design UI":           ["Build frontend"],
        "Design database":     ["Build backend"],
        "Build frontend":      ["Integrate"],
        "Build backend":       ["Integrate"],
        "Integrate":           ["Test"],
        "Test":                ["Deploy"],
        "Deploy":              [],
    },
    "durations": {
        "Define requirements": 2,
        "Design UI": 3,
        "Design database": 2,
        "Build frontend": 5,
        "Build backend": 7,
        "Integrate": 2,
        "Test": 3,
        "Deploy": 1,
    },
}

# ---------------------------------------------------------------------------
# DEMO 2: an INVALID workflow with a hidden cycle
# The loop is Write code -> Review code -> Fix bugs -> Write code.
# "Plan project" and "Set up repo" only lead INTO the loop, so they must
# NOT appear in the reported cycle. This shows DFS finding the exact loop.
# ---------------------------------------------------------------------------
CYCLE_DEMO = {
    "graph": {
        "Plan project": ["Set up repo", "Write code"],
        "Set up repo":  ["Write code"],
        "Write code":   ["Review code"],
        "Review code":  ["Fix bugs"],
        "Fix bugs":     ["Write code", "Release"],   # edge back to "Write code" = cycle
        "Release":      [],
    },
    "durations": {
        "Plan project": 1,
        "Set up repo": 1,
        "Write code": 4,
        "Review code": 2,
        "Fix bugs": 2,
        "Release": 1,
    },
}

# Lookup table used by main.py:  python main.py --demo valid
DEMOS = {
    "valid": VALID_DEMO,
    "cycle": CYCLE_DEMO,
}


def get_demo(name):
    """Return the demo dict for 'valid' or 'cycle'. Raises KeyError otherwise."""
    return DEMOS[name]