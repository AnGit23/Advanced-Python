# Chapter 02 — Exceptions in Python

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- What exceptions are and why they interrupt the normal program flow
- The difference between compile-time errors, logical errors, and runtime exceptions
- Python's exception hierarchy — `BaseException`, `Exception`, and all built-in types
- `try/except` — catching specific exception types vs catching `Exception` broadly
- Multiple `except` blocks — ordering matters: specific types always come before broad ones
- Accessing the exception object with `as e` — message, type, and cause
- `else` — code that runs only on the happy path, isolated from the error handler
- `finally` — guaranteed cleanup for database connections, file handles, and open resources
- `raise` and `raise X from Y` — signalling failures and chaining exceptions with preserved cause
- Custom exception classes — carrying structured data like `retry_after_seconds`
- AI-specific patterns: LLM API error types, JSON parse failures, retry with backoff, batch isolation

## Why This Chapter Matters

Every production AI pipeline fails. LLM APIs return rate limits. Network calls time out. OCR-extracted text cannot be parsed as a number. The question is not whether exceptions occur — it is whether the system handles them or crashes.

This chapter builds the exception-handling vocabulary needed to write AI code that is resilient: one invoice failing does not stop 399 others; a rate limit waits and retries automatically; a failed connection closes cleanly without leaking resources.

This chapter also closes an open point from [Chapter 01 — Multithreading](../01-multithreading/theory.md): unhandled exceptions inside a spawned thread are silent and do not reach the main thread. The patterns here — custom exceptions, structured logging, re-raise — apply directly to threaded AI code.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: exception hierarchy, try/except/else/finally, raise, custom exceptions, chaining, LLM API errors, retry backoff, batch isolation |
| [exceptions_demo.py](./exceptions_demo.py) | Runnable code: 10 demos from no handling → specific except → finally → custom exceptions → retry → batch |
| [exception_visualizer.html](./exception_visualizer.html) | Interactive diagram: exception flow animation, hierarchy explorer, specific vs broad comparison, AI pipeline patterns |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| Exception | An event that interrupts normal program flow — raised when something unexpected happens |
| `try` | Block containing code that might raise an exception |
| `except SomeError as e` | Catches that specific exception type (and its subclasses); `e` holds the exception object |
| `else` | Runs only if no exception was raised in `try` — keeps happy-path code out of the error handler |
| `finally` | Always runs — success, failure, or early return — used for guaranteed resource cleanup |
| `raise` | Signals a failure; propagates the exception up the call stack |
| `raise X from Y` | Wraps one exception in another while preserving the original as `__cause__` |
| Custom exception | A class that inherits `Exception`; can carry structured data like `retry_after_seconds` |
| Exception hierarchy | Class tree where catching a parent also catches all its children |
| Exponential backoff | Retry strategy: wait 2s, then 4s, then 8s — avoids hammering a rate-limited API |
| Batch isolation | Each item in a batch gets its own `try/except`; one failure does not stop the rest |

## The Scenario

ABC Ltd's AI invoice classifier calls an LLM API for each incoming vendor invoice. At month-end, 400 invoices arrive in a short window. The classifier must handle: LLM rate limits (429), network timeouts, malformed JSON responses, and OCR-corrupted amount fields — all without stopping the batch. This chapter builds every pattern needed for that resilience.

## Open Questions

> **Doubt:** When catching `Exception` as a safety net at the end of a batch loop, should the caught exception be logged at `ERROR` level or `WARNING` level? The answer depends on whether the team treats every missed classification as an error requiring immediate attention, or as a normal fallback to manual review. The logging level should be agreed with the operations team.

## Prerequisites

- Python basics: functions, classes, `for` loops
- [Chapter 01 — Multithreading](../01-multithreading/README.md) — exception handling in threads requires extra care; this chapter explains the patterns that apply there

## Next Chapter

[Chapter 03 — Data Types](../03-data-types/README.md) — how Python streams data lazily. Directly relevant to AI pipelines that process large invoice datasets without loading everything into memory.
