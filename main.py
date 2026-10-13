"""
main.py - Run the AI Workflow Task Scheduler.

    python3 main.py      # asks for a goal, then Gemini plans it

If the AI call fails, the valid demo from demo_graph.py is used instead.
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from dag_math import detect_cycle, in_degree, parallel_levels, topological_sort
from demo_graph import get_demo

console = Console()

# One colour per batch, reused if there are more batches than colours.
BATCH_COLOURS = ["cyan", "green", "yellow", "magenta", "blue", "red"]


def prerequisites(graph):
    """Reverse the edges: {task: [tasks that must finish before it]}."""
    before = {task: [] for task in graph}
    for task in graph:
        for nxt in graph[task]:
            before.setdefault(nxt, []).append(task)
    return before


def print_graph(graph):
    """Show every task with its in-degree, what it waits for and what it unlocks."""
    degree = in_degree(graph)
    before = prerequisites(graph)

    table = Table(title="Task graph  (A -> B means A must finish before B)",
                  header_style="bold", show_lines=True)
    table.add_column("Task", style="bold")
    table.add_column("In-degree", justify="center")
    table.add_column("Waits for", style="dim")
    table.add_column("Unlocks")

    for task in graph:
        # In-degree 0 = no prerequisites = can start straight away.
        deg = f"[green]{degree[task]}[/]" if degree[task] == 0 else str(degree[task])
        table.add_row(
            task,
            deg,
            ", ".join(before[task]) or "-",
            ", ".join(graph[task]) or "[dim](end)[/]",
        )
    console.print(table)


def schedule(workflow):
    """Verify the graph with dag_math and print the schedule."""
    graph = workflow["graph"]
    print_graph(graph)

    # Step 1: a plan with a loop is impossible, so check that first (DFS).
    cycle = detect_cycle(graph)
    if cycle:
        console.print(Panel(
            " -> ".join(cycle) + "\n\nThis workflow is impossible to schedule.",
            title="Cycle detected (DFS)", border_style="red",
        ))
        return
    console.print("[green]No cycle found (DFS): the graph is a DAG.[/]\n")

    # Step 2: one valid order (Kahn's algorithm).
    order = Table(title="Execution order  (Kahn's algorithm)", header_style="bold")
    order.add_column("#", justify="right", style="dim")
    order.add_column("Task")
    for i, task in enumerate(topological_sort(graph), start=1):
        order.add_row(str(i), task)
    console.print(order)

    # Step 3: tasks that can run at the same time.
    levels = parallel_levels(graph)
    batches = Table(title="Parallel batches  (tasks in one batch run at the same time)",
                    header_style="bold", show_lines=True)
    batches.add_column("Batch", justify="center")
    batches.add_column("Tasks")
    for i, batch in enumerate(levels, start=1):
        colour = BATCH_COLOURS[(i - 1) % len(BATCH_COLOURS)]
        batches.add_row(f"[{colour}]{i}[/]", f"[{colour}]" + "\n".join(batch) + "[/]")
    console.print()
    console.print(batches)
    console.print(f"[bold]{len(graph)} tasks finish in {len(levels)} steps "
                  f"instead of {len(graph)}.[/]")


def main():
    console.print(Panel("AI Workflow Task Scheduler using DAGs", style="bold cyan", expand=False))
    goal = console.input("[bold]Enter your goal:[/] ").strip()

    if not goal:
        goal = "I want to make an ecommerce website"

    try:
        from llm_client import generate_workflow
        with console.status(f"Asking Gemini to plan: [italic]{goal}[/]"):
            workflow = generate_workflow(goal)
        console.print(f"[green]Gemini planned:[/] {goal}\n")

    except Exception as e:
        console.print(f"[red]AI failed:[/] {e}")
        console.print("[yellow]Using the demo workflow instead.[/]\n")
        workflow = get_demo("valid")

    schedule(workflow)


if __name__ == "__main__":
    main()
