# Chapter 01 — Multithreading in Python

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- Why sequential execution falls short when multiple tasks must run simultaneously
- What a thread is and how it differs from a process
- Two ways to create threads: class-based (inherit `Thread`) and function-based (pass `target=`)
- Why you call `start()` and not `run()` — and what goes wrong if you get this wrong
- How the CPU scheduler decides which thread runs — and why you cannot control it
- `join()` — how to make the main thread wait for spawned threads before continuing
- I/O-bound vs CPU-bound work — the single most important question when choosing a concurrency model
- The GIL (Global Interpreter Lock) — why threads do not speed up pure Python computation
- Multiprocessing as the GIL-free alternative for CPU-heavy work
- A decision framework: when to use threads, multiprocessing, or neither

## Why This Chapter Matters

Python's default execution model is sequential. For an AI backend processing multiple financial documents, sequential means document 2 waits while document 1's LLM call completes — typically 1–3 seconds of CPU sitting idle. Threads fix this for I/O-bound work. Understanding when threads help (network waits, API calls) and when they hurt (pure computation, GIL) prevents the common mistake of threading everything or nothing.

This chapter is also the foundation for [FastAPI Chapter 03 — Async & Await](../../fastapi-learning/03-async-await/theory.md), which solves the same waiting problem with a different mechanism — coroutines instead of threads. Reading this chapter first makes the async model easier to understand.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: threads, processes, GIL, I/O vs CPU-bound, multiprocessing, decision framework |
| [threads_demo.py](./threads_demo.py) | Runnable code: class threads, function threads, download simulation, CPU-bound comparison, multiprocessing |
| [thread_visualizer.html](./thread_visualizer.html) | Interactive diagram: thread lifecycle, process vs thread memory model, GIL animation, I/O vs CPU decision tree |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| Thread | Lightweight execution unit inside a process; shares the process's memory |
| Process | Independent execution unit with its own memory and its own GIL |
| `Thread(target=fn, args=(x,))` | Creates a thread that will call `fn(x)` when started |
| `t.start()` | Asks the OS to create a new thread and run `t.run()` inside it |
| `t.run()` | Executes `run()` in the current thread — no new thread created |
| `t.join()` | Blocks the calling thread until thread `t` finishes |
| I/O-bound | Work that waits for external responses (network, disk, database) — CPU is idle during the wait |
| CPU-bound | Work that actively uses the CPU (loops, math, computation) — no waiting |
| GIL | Global Interpreter Lock — only one thread runs Python bytecode at a time (CPython limitation) |
| `multiprocessing.Process` | A new OS process with its own GIL — bypasses GIL for true CPU parallelism |

## The Scenario

ABC Ltd's FI team is building an AI invoice classifier that processes incoming vendor invoices at month-end. The classifier calls an LLM to categorise each invoice (AP invoice, service receipt, credit memo). Sequential processing is too slow for month-end volume. This chapter builds the understanding needed to decide whether threads or multiprocessing is the right tool — and why the answer depends on whether the bottleneck is network I/O or CPU computation.

## Open Questions

> **Doubt:** When calling an LLM API from multiple threads simultaneously, does each thread need its own API client object, or can they share one? Thread-safety of the OpenAI/Anthropic Python SDK client should be verified before using a shared singleton in a multi-threaded classifier.

## Prerequisites

- Python basics: functions, classes, inheritance, `for` loops — no prior concurrency knowledge needed
- Optional context: [FastAPI Chapter 03 — Async & Await](../../fastapi-learning/03-async-await/theory.md) covers the same I/O waiting problem using `async/await` — a comparison is useful but not required

## Next Chapter

[Chapter 02 — Async & Await in Python](../02-async-await/) — coroutines, `async def`, `await`, and the event loop. The async model is Python's alternative to threads for I/O-bound concurrency within a single process. FastAPI is built on it.
