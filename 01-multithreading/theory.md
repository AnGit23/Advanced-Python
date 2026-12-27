# Chapter 01 — Multithreading in Python

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
> **Purpose:** Builds the mental model of threads — what they are, why programs need them, how to create and control them, where they help, and where they hurt. Covers the GIL, I/O-bound vs CPU-bound work, and when to switch to multiprocessing.
> **Cross-reference:** The `async/await` pattern in [FastAPI Chapter 03 — Async & Await](../../fastapi-learning/03-async-await/theory.md) is the single-threaded equivalent for I/O-bound work. Both chapters solve the same waiting problem with different tools — threads here, coroutines there. Read this chapter first.

---

## 1. The Problem: Sequential Execution

By default, Python runs one line at a time. When a function is called, the entire function completes before the next line runs.

```python
# Sequential: hello finishes completely before hi starts
def hello():
    for i in range(5):
        print("Hello", i + 1)

def hi():
    for i in range(5):
        print("Hi", i + 1)

hello()
hi()
```

Output is always predictable:
```
Hello 1 → Hello 2 → Hello 3 → Hello 4 → Hello 5 → Hi 1 → Hi 2 → ...
```

This is fine until you need two things to happen at the same time.

**SAP FI context:** At ABC Ltd month-end close, three background programs run: F.01 (Balance Sheet), F.07 (Inter-company reconciliation), and FAGLGVTR (carry-forward). Run sequentially, the total time is F.01 time + F.07 time + FAGLGVTR time. Run in parallel, the total time is roughly the longest one. Threads unlock the parallel path.

**Layperson analogy:** You receive a long phone call. While talking, you also open WhatsApp to chat and check a cricket score app. You are running three "tasks" simultaneously. Your phone's operating system does the same thing with threads.

---

## 2. What Is a Thread?

Every running application is a **process** — a self-contained execution unit with its own block of memory. When you open Chrome, that is one process. When you open VS Code, that is another.

Inside each process, the actual work is done by **threads**. A thread is the smallest unit of execution within a process. One process can spawn many threads. All threads inside the same process share the same memory.

```
Process (your Python program)
│
├── Main Thread         ← always exists; runs your code top-to-bottom
├── Thread 1 (hello)   ← spawned when you call t1.start()
└── Thread 2 (hi)      ← spawned when you call t2.start()
```

**Why threads instead of new processes?**

| | Thread | Process |
|--|--------|---------|
| Memory | Shared with parent process | Own private memory |
| Creation time | Fast (lightweight) | Slow (heavy) |
| Communication | Easy — shared variables | Hard — requires IPC |
| Isolation | Low — one thread crash can affect others | High — crash stays contained |

The table shows the core trade-off: threads are cheaper to create but share memory, which introduces complexity. Processes are safer but heavier. For most I/O-bound work (the main use case in AI backends), threads are the right tool.

**SAP FI context:** An AI-based invoice classifier at ABC Ltd processes incoming vendor invoices. Each invoice needs an LLM call to classify it (AP invoice, service receipt, or credit memo). With sequential code, invoice 2 waits for invoice 1's LLM response — typically 1–3 seconds of doing nothing. With threads, all LLM calls go out at the same time. The classifier throughput at month-end (when hundreds of invoices arrive) improves dramatically.

---

## 3. Process vs Thread — Why Not Just Use More Processes?

Python's `os` module and the `subprocess` module can spawn new processes. So why threads?

**Cost comparison on a typical machine:**

| Operation | Approximate time |
|-----------|-----------------|
| Spawning a new OS thread | ~50 microseconds |
| Spawning a new OS process | ~5–50 milliseconds |
| LLM API call | 500–3000 milliseconds |

The table shows that spawning a process is 100× slower than spawning a thread. For a task that lasts milliseconds, that overhead is significant. For a task that lasts seconds (LLM call), it is acceptable — which is why multiprocessing makes sense for CPU-bound work (covered in Section 11).

**Memory:** Each process gets its own memory space. If two processes need to share data (for example, a shared counter), they must use OS-level Inter-Process Communication — pipes, queues, or shared memory — which is complex. Threads share memory automatically.

---

## 4. Creating Threads — Class Approach

The `threading` module is in Python's standard library. No installation needed.

**Method 1: Inherit from `Thread`**

```python
from threading import Thread

class Hello(Thread):               # Hello IS a Thread — it inherits all thread behaviour
    def run(self):                 # run() defines what this thread DOES when started
        for i in range(5):
            print("Hello", i + 1)

class Hi(Thread):                  # Hi IS a Thread — same pattern
    def run(self):
        for i in range(5):
            print("Hi", i + 1)

if __name__ == '__main__':
    t1 = Hello()                   # create thread object (not started yet)
    t2 = Hi()                      # create thread object (not started yet)

    t1.start()                     # launch t1 in a new thread → triggers run()
    t2.start()                     # launch t2 in a new thread → triggers run()
```

> **Why `run()` is mandatory:** `Thread` has a built-in `run()` method that does nothing. When you call `t1.start()`, Python internally calls `t1.run()`. If you override `run()` with your logic, your code runs in the new thread. If you name your method `do()` or anything else, `start()` still calls `run()` — which does nothing — and your method is never triggered in a new thread.

> **Why `if __name__ == '__main__'` matters:** On Windows, Python's multiprocessing (and some threading) needs this guard to prevent spawning processes recursively when a module is imported. Making it a habit is correct practice, especially for code that will grow to include multiprocessing.

The function approach (Section 5) is more Pythonic and preferred for new code. The class approach is shown here because existing codebases use it — you should be able to read it.

---

## 5. Creating Threads — Function Approach (Pythonic)

```python
from threading import Thread
from time import sleep

def hello():                       # plain function — no inheritance needed
    for i in range(5):
        print("Hello", i + 1)
        sleep(0.3)                 # simulate I/O wait (network call, file read, etc.)

def hi():
    for i in range(5):
        print("Hi", i + 1)
        sleep(0.3)

if __name__ == '__main__':
    t1 = Thread(target=hello)      # pass the function (not the result) — no ()
    t2 = Thread(target=hi)

    t1.start()
    t2.start()

    t1.join()                      # wait for t1 to finish before continuing
    t2.join()                      # wait for t2 to finish before continuing

    print("Bye")                   # prints only after both threads complete
```

**Passing arguments to the thread function:**

```python
def download(file_name):           # needs an argument
    print("Downloading...", file_name)
    sleep(0.5)
    print("Download complete")

files = ['invoice_batch.csv', 'vendor_master.xlsx', 'gl_postings.pdf']

threads = []
for f in files:
    t = Thread(target=download, args=(f,))   # args is always a tuple; trailing comma is required for single values
    threads.append(t)

for t in threads:
    t.start()

for t in threads:
    t.join()                       # wait for every thread before moving on

print("All downloads complete")
```

> **Why the trailing comma in `args=(f,)`:** `args` must be a tuple. `(f)` with no comma is just parentheses around `f` — it evaluates to `f` itself, not a tuple. `(f,)` creates a one-element tuple. Python requires this syntax distinction.

---

## 6. Why `start()` and Not `run()`

This is one of the most common points of confusion with threads.

```python
t1 = Hello()

t1.run()     # calls run() in the CURRENT thread — no new thread created; sequential
t1.start()   # asks the OS to create a NEW thread, then that thread calls run()
```

**What `start()` does under the hood:**

```
t1.start() is called
  → Python tells the OS: "create a new thread"
  → OS allocates a new thread context
  → OS schedules the new thread to run t1.run()
  → start() returns immediately — it does not wait
  → main thread continues to the next line
  → new thread runs t1.run() independently
```

Calling `run()` directly is a valid Python call, but it executes synchronously in the calling thread. No parallelism. No new thread. The mistake is subtle because the code runs without error — it just runs sequentially and defeats the purpose.

---

## 7. Thread Execution Order — The CPU Scheduler

After calling `start()` on two threads, you do not control which one runs first or how many iterations each gets per turn.

```
t1.start()   # requests a new thread from OS
t2.start()   # requests another new thread from OS
             # from here: order is non-deterministic
```

**Who decides the order?**

The OS thread scheduler decides. It considers:
- Which threads are ready to run
- Which CPU cores are free
- How long each thread has already been running (time-slice fairness)
- Priority levels

For a multi-core CPU, two threads can literally run at the same instant on two different cores. For a single core, the OS time-slices — giving each thread a small burst of CPU time before switching to another.

**Practical implication:** Never write code that assumes thread 1 runs before thread 2, or that alternates perfectly. The output changes between runs and between machines.

```
Run 1:  Hello 1, Hello 2, Hello 3, Hi 1, Hello 4, Hi 2, Hello 5, Hi 3, Hi 4, Hi 5
Run 2:  Hi 1, Hello 1, Hi 2, Hello 2, Hello 3, Hi 3, Hello 4, Hi 4, Hello 5, Hi 5
Run 3:  Hello 1, Hi 1, Hello 2, Hi 2, ...  (more interleaved, depending on sleep times)
```

`sleep()` does not control order — it voluntarily yields CPU time, which makes the OS scheduler more likely to switch to another thread, but the exact sequence is still not guaranteed.

---

## 8. `join()` — Synchronizing the Main Thread

When `t1.start()` is called, the main thread continues executing. It does not wait for `t1` to finish. This creates a common bug:

```python
t1 = Thread(target=hello)
t2 = Thread(target=hi)

t1.start()
t2.start()

print("Bye")       # main thread reaches this BEFORE t1 and t2 finish
                   # "Bye" prints in the middle of the output — wrong
```

The diagram below shows the three-thread model that explains this:

```
Main Thread
│
├── t1.start()  ──────────────────────────────────► Thread t1 runs hello()
│                                                        Hello 1
├── t2.start()  ──────────────────────────────────► Thread t2 runs hi()
│                                                        Hi 1
├── print("Bye")  ◄── main thread doesn't wait          Hello 2
│   "Bye" prints here ← too early                        Hi 2
                                                         ... continues
```

**`join()` fixes this by blocking the main thread:**

```python
t1.start()
t2.start()

t1.join()       # main thread pauses here until t1 finishes
t2.join()       # main thread pauses here until t2 finishes

print("Bye")    # now guaranteed to print after both threads complete
```

```
Main Thread
│
├── t1.start() ──────────────────────► Thread t1 runs hello()
│                                           Hello 1, 2, 3, 4, 5
├── t2.start() ──────────────────────► Thread t2 runs hi()
│                                           Hi 1, 2, 3, 4, 5
├── t1.join()  ◄── waits here until t1 returns ◄────────────┘
├── t2.join()  ◄── waits here until t2 returns ◄────────────┘
│
└── print("Bye")   ← guaranteed last
```

**SAP FI context:** An ABC Ltd reconciliation script spawns three threads — one to load ACDOCA balances, one to load FAGLFLEXT totals, and one to fetch exchange rates from an external service. After all three `start()` calls, the script calls `join()` on each. Only after all three complete does it compare the numbers and generate the variance report. Without `join()`, the comparison runs against empty data.

---

## 9. I/O-Bound Work — Where Threads Shine

**I/O-bound** means your code spends most of its time waiting for a response from something outside the CPU — a network call, a file read, a database query.

During that wait, the CPU does nothing. Threads let a different thread use the CPU while the first thread waits.

**Timing demonstration:**

```python
from threading import Thread
from time import sleep, time

def download(file_name):
    print("Downloading...", file_name)
    sleep(0.5)                     # simulates 0.5 seconds of network wait per file
    print("Download complete")

files = ['invoice_batch.csv', 'vendor_master.xlsx', 'gl_postings.pdf']

# Serial: 3 files × 0.5 seconds = 1.5 seconds total
start = time()
for f in files:
    download(f)
end = time()
print(f"Serial time: {end - start:.2f} seconds")

# Threaded: all 3 downloads overlap → ≈ 0.5 seconds total
threads = []
for f in files:
    t = Thread(target=download, args=(f,))
    threads.append(t)

start = time()
for t in threads:
    t.start()
for t in threads:
    t.join()
end = time()
print(f"Threaded time: {end - start:.2f} seconds")
```

Typical output:
```
Serial time: 1.52 seconds
Threaded time: 0.51 seconds
```

The threaded version is ~3× faster because all three `sleep(0.5)` calls overlap instead of stacking.

**SAP FI context (AI backend):** ABC Ltd's invoice classifier calls an LLM for each vendor invoice. With 10 invoices and each LLM call taking 1 second, serial processing takes 10 seconds. With 10 threads, all LLM calls go out simultaneously and results arrive in roughly 1 second total. This is the exact pattern used in AI backends when processing batches of financial documents.

The table below maps I/O-bound operations to their SAP FI equivalents:

Each row is a scenario where the CPU waits for an external response — the defining characteristic of I/O-bound work.

| I/O-bound operation | SAP FI / AI equivalent |
|--------------------|------------------------|
| HTTP call to LLM API | Classifying vendor invoices with GPT-4 |
| Reading from a database | Fetching ACDOCA line items for reconciliation |
| Calling an embedding service | Embedding GL account descriptions for RAG |
| Writing to a file | Generating period-end PDF reports |
| Calling an external FX rate service | Fetching EUR/USD rate for foreign currency valuation |

---

## 10. CPU-Bound Work — Where Threads Disappoint

**CPU-bound** means the CPU is the bottleneck — there is no waiting for external systems, just pure computation.

```python
from threading import Thread
from time import time

def calculate(n1, n2):             # sum of squares from n1 to n2
    total = 0
    for n in range(n1, n2):
        total += n * n             # CPU is busy this entire time — no waiting

num = 50_000_000                   # 50 million iterations

# Serial
start = time()
calculate(0, num)
end = time()
print(f"Serial: {end - start:.2f} seconds")

# Threaded — split the work in half
mid = num // 2
t1 = Thread(target=calculate, args=(0, mid))
t2 = Thread(target=calculate, args=(mid, num))

start = time()
t1.start()
t2.start()
t1.join()
t2.join()
end = time()
print(f"Threaded: {end - start:.2f} seconds")
```

Expected result — threads are no faster than serial, sometimes slightly slower:
```
Serial:   1.57 seconds
Threaded: 1.55 seconds   ← barely different, sometimes slower
```

This should not happen. Two threads should halve the time. The reason it does not is the GIL.

---

## 11. The Global Interpreter Lock (GIL)

The GIL is a mutex (mutual exclusion lock) built into CPython (the standard Python interpreter). It ensures that **only one thread executes Python bytecode at any given moment**, even on a multi-core CPU.

```
Two threads, one Python process (without GIL, expected):
  Core 1:  t1 ████████████████████████████
  Core 2:  t2 ████████████████████████████
  Time:    |====half the serial time====|

Two threads, one Python process (with GIL, actual):
  Core 1:  t1 ████░░░░████░░░░████░░░░████
  Core 2:  t2 ░░░░████░░░░████░░░░████░░░░
  (░ = waiting for GIL)
  Time:    |=========serial time=========|
```

The diagram shows why threading does not speed up CPU-bound work in Python: at any moment, only one thread holds the GIL and runs. The other waits. For CPU-bound work, the thread switching overhead (acquiring/releasing the GIL) can even make it slower than serial code.

**Why does the GIL exist?**

CPython's memory management (reference counting for garbage collection) is not thread-safe. Without the GIL, two threads could simultaneously modify an object's reference count, corrupting memory. The GIL is a pragmatic solution that trades true parallelism for memory safety.

**Why doesn't the GIL affect I/O-bound threads?**

When a thread performs I/O (network call, file read), it releases the GIL while waiting. Another thread can then acquire the GIL and run. The GIL only blocks when threads compete to execute Python bytecode — not when they are waiting for the network.

```
GIL during I/O-bound threads (fine):
  t1: ██ [releases GIL, waits for network] ░░░░░░░░░░░░ [gets GIL back] ██
  t2:    [acquires GIL] ████████████████████████████████████

GIL during CPU-bound threads (problem):
  t1: ██ [releases GIL per time-slice] ░░░ [reacquires] ██ [releases] ░░░ ...
  t2: ░░ [waits] ██ [reacquires] ░░░ ██ ...
```

---

## 12. Multiprocessing — The GIL-Free Alternative

Each Python **process** has its own GIL. Two processes can truly run Python code in parallel on two CPU cores simultaneously — no locking between them.

```python
from multiprocessing import Process    # swap Thread → Process
from time import time

def calculate(n1, n2):
    total = 0
    for n in range(n1, n2):
        total += n * n

num = 50_000_000
mid = num // 2

p1 = Process(target=calculate, args=(0, mid))    # independent process, own GIL
p2 = Process(target=calculate, args=(mid, num))  # independent process, own GIL

start = time()
p1.start()
p2.start()
p1.join()
p2.join()
end = time()
print(f"Multiprocessing: {end - start:.2f} seconds")
```

Typical output:
```
Serial:          1.57 seconds
Threaded:        1.55 seconds   ← GIL prevents true parallelism
Multiprocessing: 0.88 seconds   ← two CPU cores run simultaneously
```

Multiprocessing is roughly 2× faster because two processes use two cores simultaneously with no GIL contention.

**The trade-off:** Each process has its own memory. Data cannot be shared via variables — it must pass through queues or pipes. Process creation is slower than thread creation. For short-lived I/O-bound work, threads are still more efficient.

---

## 13. Decision Framework: Thread vs Process

The question every time is: what is the bottleneck — waiting (I/O) or computing (CPU)?

```
Is your code waiting for something outside the CPU?
  (network call, database query, file I/O, LLM API call)
        │
       YES → Use Threads (threading.Thread)
              Lightweight, fast to create, shared memory
              GIL is released during I/O waits → true concurrency
        │
        NO → Is it pure Python computation?
                   (loops, math, data processing in Python)
                        │
                       YES → Use Multiprocessing (multiprocessing.Process)
                              Each process has its own GIL → true CPU parallelism
                              Higher cost, isolated memory
                        │
                        NO → Is it single, sequential work?
                                   │
                                  YES → No concurrency needed; keep it simple
```

The table below summarises the decision for common patterns in AI/FI backends:

Each row maps a real workload type to the right concurrency tool.

| Workload | Bottleneck | Tool |
|----------|-----------|------|
| Batch LLM API calls (classify 100 invoices) | Network I/O | `threading.Thread` |
| Reading from ACDOCA for 10 company codes | Database I/O | `threading.Thread` |
| Generating embeddings via API | Network I/O | `threading.Thread` |
| Pure Python sum/aggregation on large dataset | CPU | `multiprocessing.Process` |
| Running a local LLM (Llama on CPU) | CPU | `multiprocessing.Process` |
| A single sequential financial report | No bottleneck | Neither |

**SAP FI context — the two scenarios:**

*Scenario 1 (threads win):* ABC Ltd's document classifier processes 50 vendor invoices at month-end. Each invoice requires a call to the OpenAI API (I/O-bound, ~1 second each). With 10 threads, all 10 API calls go out simultaneously, completing in ~1 second instead of 10 seconds. The GIL releases during each API wait, so true concurrency occurs.

*Scenario 2 (multiprocessing wins):* A Python script recalculates FAGLFLEXT period totals — 50 million arithmetic operations in a pure Python loop (CPU-bound). Two processes using two cores finish in roughly half the time. Threads would gain nothing because the GIL prevents parallel Python execution.

---

## 14. Summary

The table below is the chapter in one view:

| Concept | Key point |
|---------|-----------|
| Thread | Lightweight execution unit inside a process; shares memory |
| Process | Heavier, independent, own memory, own GIL |
| `Thread(target=fn, args=(x,))` | Preferred (Pythonic) way to create a thread |
| `t.start()` | Launches thread, calls `run()` in the new thread |
| `t.run()` | Executes `run()` in the **current** thread — no new thread |
| `t.join()` | Blocks the calling thread until `t` finishes |
| I/O-bound | CPU waits for external response — threads help |
| CPU-bound | CPU is the bottleneck — threads do not help (GIL) |
| GIL | Only one thread runs Python bytecode at a time — by design in CPython |
| Multiprocessing | Each process has its own GIL — true CPU parallelism |

---

## SAP Landscape Mapping

The table below shows where every threading concept from this chapter appears in production SAP agent code. File paths are relative to the agent repos on your machine.

| Concept from this chapter | SAP production file | What it does there |
|--------------------------|--------------------|--------------------|
| `threading.Lock` for shared list | `fi_check_agent_ext/app/metering.py` | Protects `_token_store` — multiple LLM callbacks write to it concurrently |
| `threading.Lock` as instance variable | `fi_check_agent_ext/app/mcp_client.py` | Prevents two threads from refreshing the IAS bearer token simultaneously |
| `threading.Lock` as class variable (singleton) | `fi_check_agent_ext/app/mcp_async_runner.py` | Thread-safe double-checked locking singleton — same pattern in `mcp_connector.py` |
| `threading.Thread` | `fi_check_agent_ext/app/mcp_async_runner.py` | Daemon thread running a persistent asyncio event loop for the sync→async bridge |
| `daemon=True` | `fi_check_agent_ext/app/mcp_async_runner.py` | Thread killed automatically when the process exits — required because the loop runs forever |
| `max_workers` concept | `fca-orchestrator/app/settings.py` | `MAX_PARALLEL = int(os.getenv("FCA_ORCH_MAX_PARALLEL", "5"))` — asyncio equivalent, not ThreadPoolExecutor |
| Parallel calls with rate cap | `fca-orchestrator/app/pipeline/nodes/dispatch.py` | `asyncio.Semaphore(MAX_PARALLEL)` + `asyncio.gather()` — the async equivalent of ThreadPoolExecutor |

**Two key differences from the tutorial:**

1. **SAP agents use `asyncio` for concurrency, not `ThreadPoolExecutor`.** The agents are async-first (LangGraph runs on asyncio). `asyncio.gather()` + `asyncio.Semaphore()` replaces `ThreadPoolExecutor` + `executor.map()`.

2. **`threading` is used as infrastructure, not as the main concurrency tool.** It appears in two specific roles: (a) protecting shared state with `Lock`, and (b) hosting a background event loop in a daemon thread so synchronous `@tool` functions can call async code.

**SAP-specific `max_workers` rule:** Set `MAX_PARALLEL` to match your SAP AI Core plan's concurrent LLM request limit — not the number of CPU cores. Agent work is I/O-bound. CPU count is irrelevant.

For the full production code with line numbers and explanation of each pattern, see `Agent-Fundamentals-draft/CH-python-threading/sap-mapping.md` (SAP internal repo only).

---

## References

- [Python threading docs](https://docs.python.org/3/library/threading.html)
- [Python multiprocessing docs](https://docs.python.org/3/library/multiprocessing.html)
- [Python GIL explained (official)](https://wiki.python.org/moin/GlobalInterpreterLock)
- [Real Python — An Intro to Threading in Python](https://realpython.com/intro-to-python-threading/) — covers `ThreadPoolExecutor`, `Lock`, daemon threads
- [Real Python — Python Concurrency: The Tricky Bits](https://realpython.com/python-concurrency/) — when to use threads vs asyncio vs multiprocessing
- [FastAPI Chapter 03 — Async & Await](../../fastapi-learning/03-async-await/theory.md) — single-threaded I/O concurrency (the alternative to threading in async frameworks)
- [FastAPI Chapter 01 — What is FastAPI](../../fastapi-learning/01-what-is-fastapi/theory.md) — where async endpoints replace threading entirely for web services
