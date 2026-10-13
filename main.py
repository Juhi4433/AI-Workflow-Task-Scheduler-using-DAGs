"""
main.py - Run the AI Workflow Task Scheduler.

    python main.py                                      # AI mode, asks for a goal
    python main.py "i want to make an ecommerce website" # AI mode, goal given
    python main.py --demo valid                         # offline demo
    python main.py --demo cycle                         # offline demo with a loop
"""

import argparse

from dag_math import critical_path, detect_cycle, in_degree, parallel_levels, topological_sort
from demo_graph import get_demo


def print_graph(graph, durations):
    """Show the graph as an adjacency list, with each task's in-degree."""
    degree = in_degree(graph)
    print("\nTask graph (A -> B means A must finish before B):")
    for task in graph:
        nxt = ", ".join(graph[task]) if graph[task] else "(none)"
        print(f"  {task} [{durations.get(task, 1)}d, in-degree {degree[task]}] -> {nxt}")


def schedule(workflow):
    """Verify the graph with dag_math and print the schedule."""
    graph = workflow["graph"]
    durations = workflow["durations"]

    print_graph(graph, durations)

    # Step 1: a plan with a loop is impossible, so check that first (DFS).
    cycle = detect_cycle(graph)
    if cycle:
        print("\nCycle detected:", " -> ".join(cycle))
        print("This workflow is impossible to schedule.")
        return

    # Step 2: one valid order (Kahn's algorithm).
    print("\nExecution order :", ", ".join(topological_sort(graph)))

    # Step 3: tasks that can run at the same time.
    print("Parallel batches:")
    for i, batch in enumerate(parallel_levels(graph), start=1):
        print(f"  Batch {i}: {', '.join(batch)}")

    # Step 4: longest chain = minimum project time.
    path, total = critical_path(graph, durations)
    print("Critical path   :", " -> ".join(path))
    print(f"Minimum time    : {total} days")


def main():
    parser = argparse.ArgumentParser(description="AI Workflow Task Scheduler using DAGs")
    parser.add_argument("goal", nargs="?", help="project goal for Gemini to plan")
    parser.add_argument("--demo", choices=["valid", "cycle"], help="run an offline demo graph")
    args = parser.parse_args()

    if args.demo:
        workflow = get_demo(args.demo)
    else:
        # Imported here so demo mode works without the Gemini package installed.
        from llm_client import generate_workflow

        goal = args.goal or input("Enter your goal: ").strip()
        if not goal:
            goal = "i want to make an ecommerce website"
        print(f"\nAsking Gemini to plan: {goal!r} ...")
        workflow = generate_workflow(goal)

    schedule(workflow)


if __name__ == "__main__":
    main()
