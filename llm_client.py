"""
llm_client.py - Ask Google Gemini to turn a goal into a task graph.

Gemini returns a list of tasks, each with its prerequisites ("depends_on").
This file converts that list into the same format used by demo_graph.py:
    "graph" : adjacency list {task: [tasks that depend on it]}
              an edge A -> B means "A must finish before B starts"

The AI only PROPOSES the plan. dag_math.py then VERIFIES and SCHEDULES it.
"""

import json
import os
import time

from google import genai
from google.genai import errors, types

try:
    from dotenv import load_dotenv  # reads GEMINI_API_KEY from a .env file
    load_dotenv()
except ImportError:
    pass  # fine if the key is already set as an environment variable

# Tried in order. If a model is busy (503) or rate-limited (429),
# we retry it a few times, then move on to the next one.
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"]
RETRIES_PER_MODEL = 3

PROMPT_TEMPLATE = """You are a project planner.
Break the following goal into 8 to 15 concrete tasks.

Goal: "{goal}"

For every task give:
  - "name": a short unique task name (2 to 5 words)
  - "depends_on": list of task names that must finish BEFORE this task starts
                  (use the exact names of other tasks; empty list if none)

Rules:
  - Dependencies must not form a loop.
  - Only use names that appear in the task list.
  - Allow independent tasks to run in parallel where it makes sense.

Return ONLY JSON in this form:
{{"tasks": [{{"name": "...", "depends_on": ["..."]}}]}}
"""


def ask_gemini(goal):
    """Send the goal to Gemini and return the parsed JSON (a dict)."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to a .env file or your environment."
        )

    client = genai.Client(api_key=api_key)
    last_error = None

    for model in MODELS:
        for attempt in range(1, RETRIES_PER_MODEL + 1):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=PROMPT_TEMPLATE.format(goal=goal),
                    # Ask Gemini to reply with pure JSON (no markdown, no extra text).
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
                return json.loads(response.text)
            except errors.APIError as e:
                # Only "busy" errors are worth retrying; anything else
                # (bad key, bad request) will not fix itself.
                if e.code not in (429, 503):
                    raise
                last_error = e
                wait = 2 ** attempt  # 2s, 4s, 8s
                print(f"  {model} is busy ({e.code}), retry {attempt}/{RETRIES_PER_MODEL} in {wait}s...")
                time.sleep(wait)
        print(f"  {model} still busy, trying the next model.")

    raise last_error


def tasks_to_graph(tasks):
    """
    Convert Gemini's task list into an adjacency list.

    Gemini says "B depends_on A", i.e. A must finish before B.
    That is the edge A -> B, so B is added to graph[A].
    """
    graph = {}

    for task in tasks:
        name = task["name"].strip()
        graph.setdefault(name, [])  # every task is a vertex, even with no edges

    for task in tasks:
        name = task["name"].strip()
        for dep in task.get("depends_on", []):
            dep = dep.strip()
            # A prerequisite Gemini forgot to list still becomes a vertex,
            # so no edge is lost.
            graph.setdefault(dep, [])
            if name not in graph[dep]:
                graph[dep].append(name)

    return {"graph": graph}


def generate_workflow(goal):
    """Goal text -> {"graph": ...} produced by Gemini."""
    data = ask_gemini(goal)
    return tasks_to_graph(data["tasks"])
