"""
llm_client.py - Ask Google Gemini to turn a goal into a task graph.

Gemini returns a list of tasks, each with its prerequisites ("depends_on").
This file converts that list into the same format used by demo_graph.py:
    "graph"     : adjacency list {task: [tasks that depend on it]}
                  an edge A -> B means "A must finish before B starts"
    "durations" : {task: time in days}

The AI only PROPOSES the plan. dag_math.py then VERIFIES and SCHEDULES it.
"""

import json
import os

from google import genai
from google.genai import types

try:
    from dotenv import load_dotenv  # reads GEMINI_API_KEY from a .env file
    load_dotenv()
except ImportError:
    pass  # fine if the key is already set as an environment variable

MODEL = "gemini-2.5-flash"

PROMPT_TEMPLATE = """You are a project planner.
Break the following goal into 8 to 15 concrete tasks.

Goal: "{goal}"

For every task give:
  - "name": a short unique task name (2 to 5 words)
  - "duration": estimated time in whole days (integer >= 1)
  - "depends_on": list of task names that must finish BEFORE this task starts
                  (use the exact names of other tasks; empty list if none)

Rules:
  - Dependencies must not form a loop.
  - Only use names that appear in the task list.
  - Allow independent tasks to run in parallel where it makes sense.

Return ONLY JSON in this form:
{{"tasks": [{{"name": "...", "duration": 1, "depends_on": ["..."]}}]}}
"""


def ask_gemini(goal):
    """Send the goal to Gemini and return the parsed JSON (a dict)."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to a .env file or your environment."
        )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL,
        contents=PROMPT_TEMPLATE.format(goal=goal),
        # Ask Gemini to reply with pure JSON (no markdown, no extra text).
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def tasks_to_graph(tasks):
    """
    Convert Gemini's task list into an adjacency list + durations.

    Gemini says "B depends_on A", i.e. A must finish before B.
    That is the edge A -> B, so B is added to graph[A].
    """
    graph = {}
    durations = {}

    for task in tasks:
        name = task["name"].strip()
        graph.setdefault(name, [])  # every task is a vertex, even with no edges
        durations[name] = int(task.get("duration", 1))

    for task in tasks:
        name = task["name"].strip()
        for dep in task.get("depends_on", []):
            dep = dep.strip()
            # A prerequisite Gemini forgot to list still becomes a vertex,
            # so no edge is lost (dag_math uses duration 1 for it).
            graph.setdefault(dep, [])
            if name not in graph[dep]:
                graph[dep].append(name)

    return {"graph": graph, "durations": durations}


def generate_workflow(goal):
    """Goal text -> {"graph": ..., "durations": ...} produced by Gemini."""
    data = ask_gemini(goal)
    return tasks_to_graph(data["tasks"])
