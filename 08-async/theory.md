# Chapter 08 — Asynchronous Python

> **Source:** [Advanced Python — Ansh Lamba (Ch-3 Async)](https://www.youtube.com) | [Real Python — Async IO in Python](https://realpython.com/async-io-python/)
> **Purpose:** Builds the mental model of coroutines, the event loop, and `await`. Covers why asyncio exists, when to use `async def`, the difference between `asyncio.sleep()` and `time.sleep()`, and how `asyncio.to_thread()` bridges synchronous libraries into async code.
> **Cross-reference:** [Chapter 01 — Multithreading](../01-multithreading/theory.md) solves the same I/O waiting problem with OS threads. Async is the lighter, single-thread alternative. Read that chapter first if you haven't.

---

## 1. Python Is Interpreted — Why This Matters for Async

Python executes code **line by line at runtime** (interpreted). It does not compile the whole file first. This means:
- Python sees line 1, executes it, then sees line 2, executes it — no look-ahead
- When line 3 is an I/O call (network request, DB query), Python sits on that line and waits

**The problem:** 100 user requests × 2-second LLM response = 200 seconds of pure waiting if handled sequentially. The CPU is idle for all 200 seconds. Asyncio reclaims that idle time.

**SAP FI context (ABC Ltd):** The agent receives a request from Joule: "Check document 1800000042". To answer this, it must call the SAP AI Core LLM (~2 seconds), query HANA memory (~0.3 seconds), and call S/4HANA OData (~0.5 seconds). Without async, a second user query queues up and waits 2.8 seconds before it even starts. With async, the second query begins immediately when the first hits its first `await`.

---

## 2. What "Python Resources" Means

When the tutor says "Python resources", he means **CPU processing cycles**.

```
Synchronous network call:
  CPU:  [send request] ░░░░░░░░░░░░░░░░░░░░░░ [receive response] [process result]
        ← CPU computing →← CPU idle, waiting for bytes ────────→← CPU computing →
```

During the `░░░` stretch, the CPU has nothing to compute — it is waiting for bytes to arrive over the network. That idle CPU time is the "resource not being used."

Asyncio's job: when one coroutine enters the `░░░` idle state, let another coroutine use the CPU instead of wasting it.

---

## 3. Coroutines — The Core Concept

A **coroutine** is a function defined with `async def`. It has two special properties:
1. Calling it does NOT execute it — it returns a coroutine object
2. It can be **suspended** at `await` points and **resumed** later

```python
import asyncio

async def process():           # coroutine definition
    print("first step")
    await asyncio.sleep(3)     # suspension point: yields control back to event loop
    print("second step")

# Wrong: calling does nothing
process()                      # returns coroutine object, nothing runs

# Correct: asyncio.run() starts the event loop and runs the coroutine to completion
asyncio.run(process())         # output: "first step" ... 3 seconds ... "second step"
```

> **Why calling alone does nothing:** A coroutine object is like an unopened envelope. The event loop is the person who opens and reads it. Without the event loop, the coroutine just sits there.

---

## 4. The Event Loop — The Scheduler

The event loop is the engine that runs coroutines. It:
1. Takes a queue of coroutines ready to run
2. Runs the first one until it hits `await` (a suspension point)
3. Suspends that coroutine, marks what it's waiting for
4. Picks the next ready coroutine and runs it
5. When a suspended coroutine's `await` completes, marks it as ready
6. Resumes it at the next iteration

```
Event loop running process1 and process2 concurrently:

process1: ████ [await asyncio.sleep(6)] ░░░░░░░░░░░░░░░ [resumes] ████
                 ↓ loop switches here
process2:        ████ [await asyncio.sleep(3)] ░░░░░░ [resumes] ████
                                                       ↑ p2 done
                 Total time: ~6 seconds (not 9)
```

Asyncio is **not parallel** (unlike threads). Only one coroutine runs at any moment. But the switching is so fast and happens at natural I/O wait points that it feels parallel for I/O-bound work.

---

## 5. `await` — The Suspension Keyword

`await` does two things:
1. **Runs** the awaited coroutine (or awaitable)
2. **Suspends** the current coroutine until the awaited thing completes

```python
async def process():
    print("first step")

    await asyncio.sleep(6)     # suspend HERE — event loop runs other coroutines
                               # resume here after 6 seconds

    print("second step")
```

Without `await`:
```python
async def process():
    print("first step")
    asyncio.sleep(6)           # WARNING: coroutine never awaited — does nothing
    print("second step")       # runs immediately — sleep was skipped
```

**Rule:** Every call to an `async def` function inside another `async def` MUST be preceded by `await`. Without `await`, the coroutine object is created but never executed.

---

## 6. Coroutine Inside a Coroutine

```python
async def process2():
    print("process2 first step")
    await asyncio.sleep(9)
    print("process2 second step")
    return "process2 completed"

async def process1():
    print("process1 first step")
    await asyncio.sleep(6)              # suspend process1 here

    result = await process2()           # run process2 and wait for its return value
    print(f"process2 result: {result}")

    print("process1 second step")

asyncio.run(process1())
```

**Without `await asyncio.gather()`:** process1 runs, suspends at sleep(6), resumes, then runs process2 sequentially. Total time: 6 + 9 = 15 seconds.

**With `asyncio.gather()`:** both run concurrently. Total time: max(6, 9) = 9 seconds (shown in next section).

---

## 7. `asyncio.gather()` — Running Multiple Coroutines Concurrently

```python
async def main():
    tasks = await asyncio.gather(
        process1(),       # coroutine 1
        process2(),       # coroutine 2
    )
    print("main completed")

asyncio.run(main())
```

`asyncio.gather()` starts all coroutines concurrently — when one suspends at `await`, the event loop runs the other. This is the async equivalent of `ThreadPoolExecutor.map()` from Chapter 1.

| ThreadPoolExecutor | asyncio.gather |
|-------------------|----------------|
| OS threads (heavy) | Coroutines (lightweight) |
| True parallelism (multiple CPU cores) | Cooperative concurrency (single thread) |
| `max_workers` caps threads | No explicit cap (use `asyncio.Semaphore`) |
| `executor.map(fn, list)` | `asyncio.gather(*[fn(x) for x in list])` |

---

## 8. `asyncio.sleep()` vs `time.sleep()`

This is a critical distinction for agent development.

```python
import time
import asyncio

async def with_time_sleep():
    print("start")
    time.sleep(3)       # BLOCKS the entire thread — event loop STOPS
    print("end")        # other coroutines cannot run during these 3 seconds

async def with_asyncio_sleep():
    print("start")
    await asyncio.sleep(3)   # SUSPENDS this coroutine only — event loop continues
    print("end")             # other coroutines run during these 3 seconds
```

**`time.sleep()` locks the event loop.** Despite being inside an `async def`, it blocks the thread. The event loop cannot switch to any other coroutine. The thread is frozen.

**`await asyncio.sleep()` yields the event loop.** The coroutine suspends, the event loop serves other coroutines, resumes this one after the delay.

**Rule:** Inside any `async def`, always use `await asyncio.sleep()`. Using `time.sleep()` inside `async def` is a bug — it defeats the entire purpose of async.

**When `time.sleep()` is acceptable:** Only in plain `def` (synchronous) functions that have no choice. The calling code runs in a separate thread away from the event loop.

---

## 9. `asyncio.to_thread()` — Bridging Sync Libraries into Async Code

Many libraries (HANA client, `requests`, file I/O) are synchronous only — they have no `async` versions. Calling them directly inside `async def` would block the event loop.

`asyncio.to_thread()` runs a synchronous function in a separate thread from a thread pool, without blocking the event loop:

```python
# memory_client.restore_context() is a synchronous function (no async)
# Running it directly would block the event loop

# Wrong:
summary = memory_client.restore_context(invoker_id)   # blocks event loop

# Correct:
summary = await asyncio.to_thread(memory_client.restore_context, invoker_id)
# Runs restore_context() in a thread pool thread
# Event loop is free during the DB call
# Returns the result when done
```

---

## 10. When to Define a Function as `async def`

```
Does the function call another async def?
  → YES → it must be async def + await those calls

Does the function do network I/O, DB queries, file I/O?
  → YES → async def (so the event loop can serve others while it waits)

Is the function called by a framework that owns an event loop?
  (Starlette, FastAPI, LangGraph, A2A SDK, uvicorn)
  → YES → async def to participate in the loop

Is the function pure computation (string formatting, math, dict iteration)?
  → YES → plain def is fine — no I/O means nothing to await
```

---

## 11. `asyncio.run()` Cannot Be Called Inside a Running Event Loop

```python
async def main():
    asyncio.run(process1())    # RuntimeError: This event loop is already running
```

`asyncio.run()` creates a NEW event loop. Inside `async def`, you are already inside a running event loop. You cannot nest loops in the same thread.

**Correct:** inside `async def`, use `await` or `asyncio.gather()`:
```python
async def main():
    await process1()           # correct
    # or
    await asyncio.gather(process1(), process2())   # correct
```

**Why this error appears in real code:** When a Jupyter notebook already runs an event loop, `asyncio.run()` fails. Solution: use `await` directly in notebook cells (Jupyter supports `await` at top level).

---

## 12. Summary

| Concept | Key point |
|---------|-----------|
| Coroutine | `async def` function; calling it returns an object; needs event loop to run |
| Event loop | The scheduler; runs coroutines, switches at `await` points |
| `await` | Suspends current coroutine; resumes when awaitable completes |
| `asyncio.run()` | Starts event loop; run this once at the top level |
| `asyncio.gather()` | Runs multiple coroutines concurrently |
| `asyncio.sleep()` | Suspends coroutine only; event loop continues |
| `time.sleep()` | Blocks entire thread; never use inside `async def` |
| `asyncio.to_thread()` | Runs sync function in thread pool; keeps event loop free |
| Event loop inside event loop | Impossible in one thread — `RuntimeError`; use `await` instead |

---

## SAP Landscape Mapping

The table below shows where every async concept appears in the SAP production agent code. File paths are relative to the agent repos on your machine.

| Concept from this chapter | SAP production file | What it does there |
|--------------------------|--------------------|--------------------|
| `async def` coroutine | `fi_check_agent_ext/app/agent.py` | `stream()`, `_restore_memory_context()`, `_persist_to_memory()` — all async |
| `async def execute()` | `fi_check_agent_ext/app/agent_executor.py:501` | A2A SDK requires async; orchestrates the full request |
| `await graph.ainvoke()` | `fi_check_agent_ext/app/agent.py:1531` | Awaits LangGraph's LLM call — the main I/O wait |
| `await asyncio.to_thread(...)` | `fi_check_agent_ext/app/agent.py:777,796,817` | Bridges sync HANA memory client into async world |
| `asyncio.run()` starts event loop | `fi_check_agent_ext/app/main.py` | uvicorn calls this internally for the server event loop |
| Event loop in daemon thread | `fi_check_agent_ext/app/mcp_async_runner.py` | A second loop in a background thread for MCP tool calls |
| `time.sleep()` in sync tool | `fi_check_agent_ext/app/tools/correction/multi_tool.py:241` | SAP correction run polling — sync function, no choice |
| `asyncio.Semaphore` as cap | `fca-orchestrator/app/pipeline/nodes/dispatch.py:54` | Rate-limits concurrent sub-agent calls (async equivalent of `max_workers`) |
| `asyncio.gather()` | `fca-orchestrator/app/pipeline/nodes/dispatch.py:95` | Dispatches parallel sub-agents concurrently |

**Two SAP-specific patterns not in the tutorial:**

1. **`asyncio.to_thread()`** — the HANA memory client is synchronous. Rather than block the event loop, every HANA call is wrapped with `asyncio.to_thread()`. This keeps the agent's event loop responsive while waiting for the database.

2. **Sync tool functions inside an async agent** — LangGraph's `@tool` functions are synchronous but the agent is async. The daemon thread in `mcp_async_runner.py` bridges this boundary: sync tools dispatch coroutines to the daemon loop via `asyncio.run_coroutine_threadsafe()`.

For the full production code with line numbers and detailed explanation, see `Agent-Fundamentals-draft/CH-python-async/sap-mapping.md` (SAP internal repo only).

---

## Practice Exercises

These are SAP FI-themed exercises to test your understanding.

**Exercise 1 — Basic coroutine:**
Write an `async def` function `fetch_gl_balance(account: str)` that prints "Fetching {account}...", waits 2 seconds (simulating an OData call), then prints "Balance received for {account}". Run it with `asyncio.run()`.

**Exercise 2 — `await` dependency:**
Add a second function `generate_report(account: str)` that calls `fetch_gl_balance()` and prints the result. The report cannot start until the balance is received — use `await` correctly.

**Exercise 3 — `asyncio.gather()`:**
Run `fetch_gl_balance("400000")` and `fetch_gl_balance("600000")` concurrently using `asyncio.gather()`. Measure total time — it should be ~2 seconds, not ~4 seconds.

**Exercise 4 — `asyncio.sleep()` vs `time.sleep()`:**
Inside `fetch_gl_balance()`, replace `await asyncio.sleep(2)` with `time.sleep(2)` and re-run Exercise 3. Observe that now total time is ~4 seconds (sequential, not concurrent) and understand why.

**Exercise 5 — `asyncio.to_thread()`:**
Write a synchronous function `save_to_file(filename: str, data: str)` that uses `time.sleep(1)` (simulating a slow file write). Call it from inside an `async def run()` using `asyncio.to_thread()`. Verify that other coroutines can run concurrently during the file write.

---

## References

- [Real Python — Async IO in Python](https://realpython.com/async-io-python/) — definitive guide; covers event loop, coroutines, `asyncio.gather()`, `asyncio.to_thread()`
- [Python asyncio docs](https://docs.python.org/3/library/asyncio.html) — official reference
- [Chapter 01 — Multithreading](../01-multithreading/theory.md) — the threading alternative; same I/O problem, different solution
