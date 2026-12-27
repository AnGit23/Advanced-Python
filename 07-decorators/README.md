# Chapter 07 — Decorators, `*args`, and `**kwargs`

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/watch?v=vAFl6tvrxOo&list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek&index=39)

## What This Chapter Covers

- **Decorators** — a function that takes a function and returns a function; wraps original behaviour with new behaviour
- **`@` syntax** — shorthand for `func = decorator(func)`; applied at import time, not at call time
- **`*args`** — collects variable positional arguments into a **tuple**; unpacked with `func(*args)`
- **`**kwargs`** — collects variable keyword arguments into a **dict**; unpacked with `func(**kwargs)`
- **`wrap(*args, **kwargs)`** — the universal wrapper signature; works for any function regardless of its parameters
- **Decorator that modifies arguments** — `greater_first` swaps `a` and `b` before passing them to the wrapped function
- **Stacked decorators** — applied bottom-up at definition; executed top-down at call time
- **`functools.wraps`** — preserves `__name__` and `__doc__` from the original function; critical when stacking decorators over `@tool`
- **Connection to `@tool`** — LangChain's `@tool` uses the same decorator mechanism; reads `__name__`, `__doc__`, and type hints to build the LLM tool schema

## Why This Chapter Matters

Every production AI pipeline uses decorators without advertising it. `@tool` in LangChain, `@app.route` in Flask, `@pytest.mark.parametrize` in test suites, `@staticmethod` and `@classmethod` from [Chapter 04](../04-oop/README.md) — all the same mechanism. Understanding how a decorator works means you can read any of these, debug them when they silently swallow errors, and write your own for logging, validation, retries, and timing.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: first-class functions, decorator anatomy, `@` syntax, `*args`, `**kwargs`, universal wrapper, argument-modifying decorators, `functools.wraps`, `@tool` comparison, SAP FI stacked decorators |
| [decorators_demo.py](./decorators_demo.py) | 8 runnable demos: `log_deco` + `greater_first` → `@` shorthand → `*args` → `**kwargs` → both together → `functools.wraps` → SAP FI stacked decorators → `@tool` simulation |
| [decorators_visualizer.html](./decorators_visualizer.html) | Interactive: decorator call chain step-through, `*args` / `**kwargs` / both tabs, stacked decorator execution trace, `log_deco` vs `@tool` comparison |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| Decorator | A function that takes a function and returns a (usually enhanced) function |
| `@syntax` | `@log_deco` above a `def` = `func = log_deco(func)` — syntactic sugar |
| `*args` | Collects positional args into a tuple; `func(*args)` unpacks them back |
| `**kwargs` | Collects keyword args into a dict; `func(**kwargs)` unpacks them back |
| Universal wrapper | `wrap(*args, **kwargs)` — works for any function signature |
| Argument-modifying decorator | Decorator that changes what gets passed to the original function (e.g. `greater_first`) |
| Stacked decorators | Multiple `@decorators` on one function — applied bottom-up, executed top-down |
| `functools.wraps` | Copies `__name__`, `__doc__` onto `wrap` so the original function's identity survives |
| `@tool` | LangChain decorator — same Python mechanism; builds an LLM-callable tool from `__name__`, `__doc__`, and type hints |

## The Scenario

ABC Ltd's pipeline uses two stacked decorators on every posting function:

- **`@log_posting`** — logs the function name, all arguments, and the return value for the audit trail
- **`@validate_amount`** — rejects negative amounts before the function runs; raises `ValueError`

Both decorators are applied once at definition time and fire on every call transparently. Neither knows about the posting logic inside the function they wrap.

A simplified `@tool` decorator built in Demo 8 shows how `__name__` becomes the LLM-visible tool name and `__doc__` becomes the description — the same `classify_invoice` function becomes a tool the agent can discover and call.

## Open Questions

> **Abstract Base Classes and duck typing:** `@tool` works because `classify_invoice` has a `classify`-compatible signature — same duck typing from [Chapter 06](../06-polymorphism/README.md). The difference is that `@tool` builds a schema from the type hints, so the LLM knows exactly what arguments to send. Chapter 08 — Abstract Base Classes will show the formal way to enforce these signatures.

> **Retry decorator:** A common production pattern is `@retry(max_attempts=3)` — a parameterised decorator (a decorator factory). That adds one more level of nesting: an outer function that takes parameters and returns the actual decorator. The same `*args` / `**kwargs` mechanics apply throughout.

## Prerequisites

- [Chapter 04 — OOP](../04-oop/README.md) — `@staticmethod` and `@classmethod` are the first decorators in this series
- [Chapter 06 — Polymorphism](../06-polymorphism/README.md) — duck typing explains why `@tool` works with any function that has the right signature

## Next Chapter

Chapter 08 — Abstract Base Classes — formally declaring the interface that duck typing only implies; `abc.ABC`, `@abstractmethod`, and `TypeError` at class definition time instead of `AttributeError` at call time.
