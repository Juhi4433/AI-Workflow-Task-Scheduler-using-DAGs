# AI Workflow Task Scheduler using Directed Acyclic Graphs

**Course:** Mathematical Foundations for Computer Science (2CS802CC26)
**Assignment:** Innovative Application Assignment
**Student(s):** [Preksha Parekh] ([25BCE370]), [Juhi Parmar] ([25BCE375])

---

## 1. What this project does

Every project is a set of tasks, and some tasks must finish before others can start
(you can't test an app before you build it).

This program takes a goal such as *"Build a Notion dashboard for student developers"*
and:

1. Asks an AI (Google Gemini) to break the goal into tasks and dependencies.
2. Uses discrete mathematics (graph theory) to check that the plan is possible.
3. Works out a valid order to do the tasks, and which tasks can run at the same time.

The AI **proposes** the plan, and the math **verifies and schedules** it.

---

## 2. Mathematical concepts used (Graph Theory)

| Concept | How it is used here |
|---|---|
| **Directed graph G = (V, E)** | Each task is a vertex. An edge A -> B means "A must finish before B starts". |
| **Adjacency list** | The graph is stored as a Python dictionary: `{"A": ["C"], "B": ["C"]}` |
| **DAG (Directed Acyclic Graph)** | A plan can only be scheduled if it has no loops. |
| **In-degree** | Number of tasks a task is waiting for. In-degree 0 means it can start now. |
| **Depth First Search (DFS)** | Detects a cycle: if DFS reaches a vertex that is already on its current path (a back edge), there is a loop. |
| **Kahn's Algorithm (topological sort)** | Repeatedly picks tasks with in-degree 0 to produce a valid execution order. |
| **Parallel levels** | Kahn's algorithm in batches. Tasks in one batch can run at the same time. |

Related course topics: a DAG defines a **partial order** (Relations), and the fact that
every DAG has a vertex with in-degree 0 can be proved by contradiction (Proof Techniques).

All algorithms are written by hand in `dag_math.py`, with no graph libraries.
Each one runs in O(V + E) time, where V is the number of tasks and E the number of dependencies.

---

## 3. Project structure

```
AI-Workflow-Task-Scheduler-using-DAGs/
├── dag_math.py        # the discrete math algorithms (no AI code)
├── llm_client.py      # calls the Gemini API and returns a task graph
├── demo_graph.py      # hardcoded sample graphs (used when the AI is unavailable)
├── main.py            # asks for a goal, runs the math, prints the results
├── requirements.txt   # Python packages needed
├── .env               # your API key (not uploaded to GitHub)
├── .gitignore
└── README.md          # this file
```

`dag_math.py` never imports the AI code or the demo data, so the math works on a
graph from any source.

**Python packages used** (`requirements.txt`):

| Package | Why |
|---|---|
| `google-genai` | Official Google Gemini SDK, used in `llm_client.py` |
| `python-dotenv` | Reads `GEMINI_API_KEY` from the `.env` file |
| `rich` | Coloured tables and panels in the terminal output (display only) |

---

## 4. How to run

### Step 1: Install requirements
```bash
python3 -m pip install -r requirements.txt
```
Use `python3 -m pip` rather than plain `pip`. If you have more than one Python
installed, `pip` may install into a different Python than the one that runs
`python3`, and you will get `No module named 'google'`.

### Step 2: Add your API key
Create a file named `.env` in the project folder with one line:
```
GEMINI_API_KEY=your_actual_key_here
```
You can get a free key from Google AI Studio.

### Step 3: Run
```bash
python3 main.py
```
Type a goal when asked, for example `i want to make an ecommerce website`.
Pressing Enter without typing uses that ecommerce goal as the default.

If the AI call fails (no internet, no key, or Gemini is busy), the program prints
the error and uses the valid demo from `demo_graph.py` instead, so it always
produces a result.

**To see cycle detection** on the demo with a deliberate loop:
```bash
python3 -c "from main import schedule; from demo_graph import get_demo; schedule(get_demo('cycle'))"
```

### Which Gemini model is used
`llm_client.py` tries these models in order:
`gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.5-flash`, `gemini-3.5-flash-lite`.
If a model replies that it is busy (error 503) or rate-limited (error 429), the
program waits 2, 4, then 8 seconds between retries, then moves on to the next
model. Any other error (for example a wrong API key) stops immediately.

---

## 5. How it works (step by step)

1. **Get the graph** from the AI, or from `demo_graph.py`. Gemini returns each task
   with a `depends_on` list; `llm_client.py` turns "B depends on A" into the edge
   A -> B.
2. **Clean the graph:** every task becomes a vertex, even with no edges, and a
   prerequisite the AI forgot to list as a task is still added, so no edge is lost.
3. **Detect a cycle (DFS):** if one is found, the loop is printed and the program stops,
   because a plan with a loop is impossible.
4. **Topological sort (Kahn's):** gives one valid order of tasks.
5. **Parallel levels:** groups tasks that can run together.

---

## 6. Sample output

The real program prints coloured tables (using `rich`); the colours are not shown here.

### AI mode: `python3 main.py`, goal `i want to make an ecommerce website`
Gemini planned 11 tasks. The task graph table is cut short here.
```
No cycle found (DFS): the graph is a DAG.

   Execution order  (Kahn's algorithm)
┏━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃  # ┃ Task                             ┃
┡━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│  1 │ Define project requirements      │
│  2 │ Design UI UX wireframes          │
│  3 │ Set up dev environment           │
│  4 │ Design database schema           │
│  5 │ Develop frontend user interface  │
│  6 │ Build backend API services       │
│  7 │ Integrate payment gateway        │
│  8 │ Build product catalog system     │
│  9 │ Implement shopping cart checkout │
│ 10 │ Perform end to end testing       │
│ 11 │ Deploy to production environment │
└────┴──────────────────────────────────┘

Parallel batches  (tasks in one batch run at the same time)
┏━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Batch ┃ Tasks                            ┃
┡━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│   1   │ Define project requirements      │
├───────┼──────────────────────────────────┤
│   2   │ Design UI UX wireframes          │
│       │ Set up dev environment           │
│       │ Design database schema           │
├───────┼──────────────────────────────────┤
│   3   │ Develop frontend user interface  │
│       │ Build backend API services       │
├───────┼──────────────────────────────────┤
│   4   │ Integrate payment gateway        │
│       │ Build product catalog system     │
├───────┼──────────────────────────────────┤
│   5   │ Implement shopping cart checkout │
├───────┼──────────────────────────────────┤
│   6   │ Perform end to end testing       │
├───────┼──────────────────────────────────┤
│   7   │ Deploy to production environment │
└───────┴──────────────────────────────────┘
11 tasks finish in 7 steps instead of 11.
```
Gemini's answer is different on every run, so your tasks will not match exactly.

### Workflow with a cycle (demo)
```
               Task graph  (A -> B means A must finish before B)
┏━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Task         ┃ In-degree ┃ Waits for               ┃ Unlocks                 ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Plan project │     0     │ -                       │ Set up repo, Write code │
├──────────────┼───────────┼─────────────────────────┼─────────────────────────┤
│ Set up repo  │     1     │ Plan project            │ Write code              │
├──────────────┼───────────┼─────────────────────────┼─────────────────────────┤
│ Write code   │     3     │ Plan project, Set up    │ Review code             │
│              │           │ repo, Fix bugs          │                         │
├──────────────┼───────────┼─────────────────────────┼─────────────────────────┤
│ Review code  │     1     │ Write code              │ Fix bugs                │
├──────────────┼───────────┼─────────────────────────┼─────────────────────────┤
│ Fix bugs     │     1     │ Review code             │ Write code, Release     │
├──────────────┼───────────┼─────────────────────────┼─────────────────────────┤
│ Release      │     1     │ Fix bugs                │ (end)                   │
└──────────────┴───────────┴─────────────────────────┴─────────────────────────┘
╭──────────────────────────── Cycle detected (DFS) ────────────────────────────╮
│ Write code -> Review code -> Fix bugs -> Write code                          │
│                                                                              │
│ This workflow is impossible to schedule.                                     │
╰──────────────────────────────────────────────────────────────────────────────╯
```
"Plan project" and "Set up repo" lead into the loop but are not part of it, so DFS
leaves them out of the reported cycle.

---

## 7. Limitations

- The AI can return invalid graphs (a loop, a missing task, bad JSON). The math
  layer catches loops, and the valid demo is the fallback.
- Gemini models are sometimes overloaded (error 503). The program retries and
  switches models, but on a busy day this can take about a minute before it
  either succeeds or falls back to the demo.
- The dependencies are suggested by the AI, so a human should review them.
- Only dependencies are modelled. Task durations and the number of workers are ignored.

## 8. Real-world uses of this idea

Build systems (Make, Gradle), course prerequisites, project planning,
and data pipelines (Airflow).