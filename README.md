# Python Learning — AI-Focused Series

Practical Python for developers building AI-powered applications on SAP and cloud platforms. Each chapter introduces a concept needed to understand or build production AI systems, grounded in SAP FI (Financial Accounting) scenarios.

---

## Why This Course?

AI agents, LLM pipelines, and document classifiers are rarely bottlenecked by prompt quality alone. They are bottlenecked by **how Python runs their code**: is work happening in parallel or sequentially? Is the CPU spinning while the network is idle? Can shared state be corrupted by two threads writing at the same time?

This series starts from those fundamentals and builds toward the patterns that appear in real AI backends.

---

## Chapters

| # | Chapter | Core Concept | Status |
|---|---------|--------------|--------|
| 01 | [Multithreading](./01-multithreading/README.md) | threads, GIL, I/O-bound vs CPU-bound | ✅ Ready |
| 02 | [Exceptions](./02-exceptions/README.md) | try/except/finally, custom exceptions, retry, batch isolation | ✅ Ready |
| 03 | [Data Types](./03-data-types/README.md) | list, tuple, set, dict — operations and AI pipeline patterns | ✅ Ready |
| 04 | [OOP: Classes and Objects](./04-oop/README.md) | class, object, self, __init__, instance/class variables, static/class methods | ✅ Ready |
| 05 | [Inheritance](./05-inheritance/README.md) | IS-A relationship, super(), MRO, diamond problem, mixins | ✅ Ready |
| 06 | [Polymorphism](./06-polymorphism/README.md) | duck typing, implicit interface, type hints vs runtime | ✅ Ready |
| 07 | [Decorators](./07-decorators/README.md) | decorator anatomy, `*args`/`**kwargs`, stacked decorators, `@tool` | ✅ Ready |
| 08 | [Async Python](./08-async/README.md) | coroutines, event loop, `await`, `asyncio.gather()`, `asyncio.to_thread()` | ✅ Ready |

The table above will be updated as new chapters are added.

---

## Running Context — ABC Ltd

All chapters use a shared scenario to make examples consistent:

**ABC Ltd** runs SAP S/4HANA for financial accounting. Their AI team is building a Python backend that:

- Classifies incoming vendor invoices using an LLM API (OpenAI / Anthropic)
- Queries ACDOCA and FAGLFLEXT tables via an RFC gateway
- Generates GL-posting audit summaries for the month-end close team

This backend is the testbed where every concept in this series is applied.

---

## Learning Path

```
01-multithreading/
   │
   ├── theory.md           ← read first
   ├── threads_demo.py     ← run and observe
   └── thread_visualizer.html ← open in browser
```

Each chapter follows this structure. Start with `theory.md`, then run the demo to see the numbers, then open the visualizer to build the mental model.

---

## Prerequisites

- Python 3.10 or later
- Basic Python: functions, classes, `import`
- No prior concurrency experience required
- SAP domain knowledge is helpful but not required — all SAP terms are explained inline

---

## Related Courses

- [fastapi-learning](../fastapi-learning/README.md) — async/await, route handling, middleware; builds directly on [Chapter 08 — Async](./08-async/README.md) and [Chapter 01 — Multithreading](./01-multithreading/README.md) from this series
