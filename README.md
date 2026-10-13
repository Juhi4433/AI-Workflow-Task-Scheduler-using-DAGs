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
ai_workflow_orchestrator/
├── dag_math.py        # the discrete math algorithms (no AI code)
├── llm_client.py      # calls the Gemini API and returns a task graph
├── demo_graphs.py     # hardcoded sample graphs (work without internet)
├── main.py            # runs everything and prints results
├── requirements.txt   # Python packages needed
├── .env               # your API key (not uploaded to GitHub)
├── .gitignore
└── README.md          # this file
```

`dag_math.py` never imports the AI code or the demo data, so the math works on a
graph from any source.

---

## 4. How to run

### Step 1: Install requirements
```bash
pip install -r requirements.txt
```

### Step 2: Add your API key (only for AI mode)
Create a file named `.env` in the project folder with one line:
```
GEMINI_API_KEY=your_actual_key_here
```
You can get a free key from Google AI Studio.

### Step 3: Run

**Demo mode (no API key or internet needed):**
```bash
python main.py --demo valid     # a valid workflow
python main.py --demo cycle     # a workflow with a deliberate loop
```

**AI mode:**
```bash
python main.py
```
Then type a goal when asked. If the AI call fails, the program prints the error and
falls back to the valid demo.

---

## 5. How it works (step by step)

1. **Get the graph** from the AI, or from `demo_graphs.py`.
2. **Clean the graph:** make sure every task appears as a key and every value is a list.
3. **Detect a cycle (DFS):** if one is found, the loop is printed and the program stops,
   because a plan with a loop is impossible.
4. **Topological sort (Kahn's):** gives one valid order of tasks.
5. **Parallel levels:** groups tasks that can run together.

---

## 6. Sample output

### Valid workflow: `python main.py --demo valid`
```
[PASTE YOUR REAL OUTPUT HERE]
```
Expected shape:
```
Cycle check: no cycle found, the workflow is a valid DAG.

Execution order:
  1. Define requirements
  2. Design UI
  3. Design database
  4. Build frontend
  5. Build backend
  6. Integrate
  7. Test
  8. Deploy

Parallel batches (tasks in a batch can run together):
  Batch 1: Define requirements
  Batch 2: Design UI, Design database
  Batch 3: Build frontend, Build backend
  Batch 4: Integrate
  Batch 5: Test
  Batch 6: Deploy
```

### Workflow with a cycle: `python main.py --demo cycle`
```
[PASTE YOUR REAL OUTPUT HERE]
```
Expected shape:
```
CYCLE DETECTED: Write code -> Review code -> Fix bugs -> Write code
This workflow is impossible to schedule: these tasks wait on each other.
```

### AI mode: `python main.py`
```
[PASTE A REAL RUN HERE, with the goal you typed. Delete this section if AI mode did not work.]
```

---

## 7. Limitations

- The AI can return invalid graphs (a loop, a missing task, bad JSON). The math
  layer catches loops, and demo mode is the fallback.
- The dependencies are suggested by the AI, so a human should review them.
- Only dependencies are modelled. Task durations and the number of workers are ignored.

## 8. Real-world uses of this idea

Build systems (Make, Gradle), course prerequisites, project planning,
and data pipelines (Airflow).