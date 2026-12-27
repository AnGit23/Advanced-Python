# Chapter 06 — Polymorphism via Duck Typing

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- **Polymorphism** — poly (many) + morphism (forms): one call, different behaviour depending on which object is passed
- **Duck typing** — "if a bird quacks like a duck, it is a duck"; Python checks for the method, not the class name
- **Type hints are not enforcement** — `: Laptop` in a parameter is documentation for humans and static analysis tools; the runtime ignores it
- **AttributeError** — what happens when the duck test fails (the object does not have the required method)
- **`hasattr()` for safe duck typing** — check before calling when you do not control what gets passed in
- **Inheritance-based polymorphism vs duck typing** — both produce "one call, different behaviour"; duck typing requires no inheritance

## Why This Chapter Matters

Every Python framework you will use relies on duck typing. When you pass a file, a `StringIO`, or any object that has `read()` to a function expecting a file-like object — that is duck typing. When you swap one LLM client for another because they both expose `.create()` — duck typing. When you pass a custom exception to `raise` — duck typing on `__str__` and `args`.

Duck typing is also the reason Python type hints exist: without them, the implicit contract ("this parameter needs `build()`") is invisible to IDEs and static checkers. Understanding duck typing lets you read type hints for what they are — documentation — rather than mistaking them for runtime enforcement.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: definition, duck typing rule, type hint vs runtime, `AttributeError`, `hasattr()`, SAP FI batch posting and classifier swapping, duck typing vs inheritance comparison |
| [polymorphism_demo.py](./polymorphism_demo.py) | 6 runnable demos: basic duck typing → type hint ignored → AttributeError → `hasattr()` → SAP FI batch posting → LLM classifier swap |
| [polymorphism_visualizer.html](./polymorphism_visualizer.html) | Interactive: duck test selector, type hint step-through, SAP FI batch posting, classifier swap with live results |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| Polymorphism | One interface, multiple behaviours depending on the object |
| Duck typing | Python checks for the **method**, not the **class name** |
| Implicit interface | The set of methods a caller expects — not declared, only documented |
| Type hint | `: Laptop` — annotation for humans and IDEs; not enforced at runtime |
| `AttributeError` | Raised when Python looks for a method and cannot find it |
| `hasattr(obj, "method")` | Returns `True` if `obj` has an attribute named `"method"` |
| Duck test | Does this object have the method? Yes → duck. No → not a duck |

## The Scenario

ABC Ltd's AI pipeline uses duck typing in two places:

1. **Batch posting** — `post_all(documents)` accepts a list of `InvoiceDocument`, `PaymentDocument`, and `JournalEntry` objects. No common base class. All three implement `post()`. The function calls `doc.post()` on each; duck typing makes it work.

2. **LLM backend swap** — `run_pipeline(classifier, documents)` calls `classifier.classify(doc_text)`. When the team switches from OpenAI to Anthropic for cost reasons, they swap the classifier object. The pipeline function never changes.

## Open Questions

> **Duck typing vs Abstract Base Classes:** Duck typing requires nothing from the class. Abstract Base Classes (ABCs, Chapter 07) let you formally declare the required interface and raise `TypeError` at object creation time if a subclass does not implement it. ABCs give you the safety of inheritance checking with the flexibility of duck typing. See [Chapter 07] when it is added.

> **Connection to `__dunder__` methods:** Python uses duck typing internally. The `+` operator calls `__add__`. `for x in obj` calls `__iter__`. `str(obj)` calls `__str__`. Every built-in operation is a duck test on a dunder method. See [Chapter 04 — OOP](../04-oop/theory.md) for the dunder methods table.

## Prerequisites

- [Chapter 04 — OOP](../04-oop/README.md) — instance methods, `self`, the concept of "calling a method on an object" is what duck typing tests
- [Chapter 05 — Inheritance](../05-inheritance/README.md) — understanding inheritance-based polymorphism makes the distinction between the two forms clear

## Next Chapter

[Chapter 07 — Decorators](../07-decorators/README.md) — decorator anatomy, `*args` / `**kwargs`, stacked decorators, `functools.wraps`, and how `@tool` in LangChain uses the same mechanism.
