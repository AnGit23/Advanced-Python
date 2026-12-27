# Chapter 05 — Inheritance

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- **What inheritance is** — the IS-A relationship: `InvoiceDocument` IS-A `BaseDocument`; why code reuse through inheritance is cleaner than copy-paste
- **Inheritance syntax** — `class B(A):` and what Python does behind the scenes
- **Types of inheritance** — single-level (A→B), multi-level (A→B→C), multiple (`class C(A, B)`)
- **The `__init__` gotcha** — when a child overrides `__init__`, the parent's `__init__` is NOT automatically called
- **`super().__init__()`** — how to chain parent initializers so instance variables from both levels exist on the object
- **`super().method()`** — calling the parent's version of any method from the child
- **Method Resolution Order (MRO)** — left-to-right in the inheritance list; C3 linearization; the diamond problem; `Class.__mro__`
- **Every class inherits from `object`** — the root of all Python classes; built-in dunder methods like `__str__` and `__new__` come from there
- **`isinstance()` and `issubclass()`** — runtime type checking across the hierarchy

## Why This Chapter Matters

Inheritance is the mechanism behind every custom exception (`class InvoiceError(Exception)` — from [Chapter 02](../02-exceptions/README.md)), every class-based thread (`class InvoiceFetcher(threading.Thread)` — from [Chapter 01](../01-multithreading/README.md)), and every framework base class (Flask's `View`, SQLAlchemy's `Base`).

Understanding `super()` and MRO is critical when debugging silent failures: an `__init__` that "just doesn't run" almost always means `super().__init__()` was forgotten.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: syntax, three inheritance types, the `__init__` gotcha, `super()`, MRO, diamond problem, SAP FI hierarchy, `isinstance`/`issubclass` |
| [inheritance_demo.py](./inheritance_demo.py) | 9 runnable demos: basic inheritance → `__init__` gotcha → `super()` fix → multi-level → multiple → MRO → diamond → SAP FI document hierarchy |
| [inheritance_visualizer.html](./inheritance_visualizer.html) | Interactive: inheritance type diagrams, `super()` chain step-through, MRO explorer, SAP FI hierarchy with attribute tracing |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| Inheritance | Child class automatically receives all attributes and methods of the parent class |
| IS-A relationship | `InvoiceDocument IS-A BaseDocument` — the test for whether inheritance is the right tool |
| `class B(A)` | Syntax to make B a child of A |
| Single-level | One parent, one child: A→B |
| Multi-level | A chain: A→B→C; B inherits A, C inherits B (and therefore also A) |
| Multiple inheritance | One child, multiple parents: `class C(A, B)` |
| `__init__` gotcha | Child overriding `__init__` does NOT automatically call parent's `__init__` |
| `super()` | Proxy that delegates a call to the parent class according to the MRO |
| MRO | Method Resolution Order — the sequence Python searches when looking up an attribute or method |
| C3 linearization | The algorithm that computes MRO; guarantees left-to-right priority and no duplicates |
| Diamond problem | D inherits B and C, both inherit A — MRO ensures A's method runs exactly once |
| `Class.__mro__` | Tuple you can inspect to see the full resolution order |
| `isinstance(obj, Cls)` | True if `obj` is an instance of `Cls` or any of its subclasses |
| `issubclass(Sub, Base)` | True if `Sub` is `Base` or inherits from it |

## The Scenario

ABC Ltd's document model is refactored as an inheritance hierarchy:

- **`BaseDocument`** — `COMPANY_CODE = "1000"`, `doc_number`, `posting_date`, `validate()`, `to_dict()`, `__str__()`
- **`InvoiceDocument(BaseDocument)`** — adds `vendor_id`, `amount`, `classify()`, overrides `to_dict()` via `super().to_dict()`
- **`PaymentDocument(BaseDocument)`** — adds `payment_method`, `amount`, shares `validate()` without re-implementing it
- **`AuditMixin`** — standalone mixin: `log_change(field, old, new)` prints an audit trail; no document state of its own
- **`AuditedInvoice(InvoiceDocument, AuditMixin)`** — multiple inheritance; has the full invoice API plus audit logging; MRO: AuditedInvoice → InvoiceDocument → BaseDocument → AuditMixin → object

## Open Questions

> **Why does `super()` know which class is "next"?** `super()` uses the MRO of the actual object being created, not the class where `super()` is written. In a diamond scenario, `super()` in B does not go to A; it goes to C (the next entry in D's MRO). This cooperative chaining is how the diamond problem is solved without any class knowing about the others.

> **Mixins and multiple inheritance:** `AuditMixin.log_change()` uses `self.doc_number`, which it does not set itself — it assumes `InvoiceDocument`'s `__init__` already ran. This is the implicit contract in mixin design. See [Chapter 04 — OOP](../04-oop/README.md) for the instance variable lifecycle that makes this possible.

## Prerequisites

- [Chapter 04 — OOP: Classes and Objects](../04-oop/README.md) — class syntax, `self`, `__init__`, instance variables are all prerequisites
- [Chapter 02 — Exceptions](../02-exceptions/README.md) — `class CustomError(Exception)` is the simplest inheritance example; re-read it now that you understand what inheritance does

## Next Chapter

[Chapter 06 — Polymorphism via Duck Typing](../06-polymorphism/README.md) — one call, different behaviour; type hints vs runtime enforcement; swapping LLM backends without changing pipeline code.
