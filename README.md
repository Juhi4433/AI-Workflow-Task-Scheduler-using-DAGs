# AI Workflow Task Scheduler using Directed Acyclic Graphs

**Course:** Mathematical Foundations for Computer Science (2CS802CC26)
**Assignment:** Innovative Assignment
**Student(s):** [Preksha Parekh(25BCE370), Juhi Parmar(25BCE375)]

---

## 1. What this project does

Every project is a set of tasks, and some tasks must finish before others can start
(you can't test the app before you build it).

This program takes a goal such as *"Build a Notion dashboard for student developers"*
and:

1. Asks an AI (Google Gemini) to break the goal into tasks and dependencies.
2. Uses discrete mathematics (graph theory) to check that the plan is possible.
3. Works out the order to do the tasks, which tasks can run at the same time,
   and the shortest possible total time.

The AI **proposes** the plan, and the math **verifies and schedules** it.

---

## 2. Mathematical concepts used (Graph Theory)

| Concept | How it is used here |
|---|---|
| **Directed graph G = (V, E)** | Each task is a vertex. An edge A -> B means "A must finish before B starts". |
| **Adjacency list** | The graph is stored as a Python dictionary: `{"A": ["C"], "B": ["C"]}` |
| **DAG (Directed Acyclic Graph)** | A plan can only be scheduled if it has no loops. |
| **In-degree** | Number of tasks a task is waiting for. In-degree 0 means it can start now. |
| **Depth First Search (DFS)** | Detects a cycle: if DFS reaches a vertex that is already on its current path, there is a loop. |
| **Kahn's Algorithm (topological sort)** | Repeatedly picks tasks with in-degree 0 to produce a valid execution order. |
| **Parallel levels** | Kahn's algorithm in batches. Tasks in one batch can run at the same time. |
| **Critical path (longest path)** | The slowest chain of tasks, which decides the minimum project time. |

Related course topics: a DAG is a **partial order** (Relations), and the fact that
every DAG has a vertex with in-degree 0 can be proved (Proof Techniques).

All algorithms are written by hand in `dag_math.py`, with no graph libraries.
Each runs in O(V + E) time.

---

## 3. Project structure

```
ai_workflow_orchestrator/
├── dag_math.py        # the discrete math algorithms 
├── llm_client.py      # calls the Gemini API and returns a task graph
├── demo_graphs.py     # hardcoded sample graphs (work without internet)
├── main.py            # runs everything and prints results
├── requirements.txt   # Python packages needed
├── .env               # your API key (not uploaded to GitHub)
└── README.md          # this file
```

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

**Demo mode, no API key or internet needed:**
```bash
python main.py --demo valid     # a valid workflow
python main.py --demo cycle     # a workflow with a deliberate loop
```

**AI mode:**
```bash
python main.py
```
Then type a goal when asked.

**Test only the math:**
```bash
python dag_math.py
```

---

## 5. How it works (step by step)

1. **Get the graph:** from the AI, or from `demo_graphs.py`.
2. **Detect a cycle (DFS):** if one is found, the loop is printed and the program stops,
   because a plan with a loop is impossible.
3. **Topological sort (Kahn's):** gives one valid order of tasks.
4. **Parallel levels:** groups tasks that can run together.
5. **Critical path:** finds the longest chain and the minimum total time.

---

## 6. Sample output

### Valid workflow (`python main.py --demo valid`)
```
[PASTE YOUR REAL OUTPUT HERE]
```
Expected shape:
```
Execution order : Boil water, Toast bread, Pour tea, Eat
Parallel batches:
  Batch 1: Boil water, Toast bread
  Batch 2: Pour tea
  Batch 3: Eat
Critical path   : Toast bread -> Pour tea -> Eat
Minimum time    : 8 minutes
```

### Workflow with a cycle (`python main.py --demo cycle`)
```
[PASTE YOUR REAL OUTPUT HERE]
```
Expected shape:
```
Cycle detected: Task Y -> Task Z -> Task Y
This workflow is impossible to schedule.
```

### AI mode
```
[PASTE A REAL RUN HERE, with the goal you typed]
```

---

## 7. Limitations

- The AI can return invalid graphs (a loop, a missing task, bad JSON). The math
  layer catches loops, and the demo mode is the fallback.
- Durations are estimates given by the AI, not real measurements.
- The critical path assumes unlimited workers.

## 8. Real-world uses of this idea

Build systems (Make, Gradle), course prerequisites, project planning (PERT/CPM),
and data pipelines (Airflow).