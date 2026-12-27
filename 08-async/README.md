# Chapter 08 — Asynchronous Python

> **Source:** [Advanced Python — Ansh Lamba (Ch-3 Async)](https://www.youtube.com) | [Real Python — Async IO in Python](https://realpython.com/async-io-python/)
> **Purpose:** Understand coroutines, the event loop, and `await` — and why the entire fi_check_agent_ext agent is built on asyncio.

## Files

| File | Contents |
|------|----------|
| `theory.md` | Coroutines, event loop, `await`, `asyncio.sleep` vs `time.sleep`, `asyncio.to_thread`, when to use `async def` |

## Cross-references

- [Chapter 01 — Multithreading](../01-multithreading/theory.md) — threading solves the same waiting problem with OS threads; async solves it with coroutines (lighter, single-thread)
- [Chapter 06 — Polymorphism](../06-polymorphism/theory.md) — `AsyncGenerator` type used in `stream()` return annotation
