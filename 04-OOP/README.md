# Chapter 04 — Object-Oriented Programming: Classes, Objects, and Methods

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- **Class and object basics** — blueprint analogy: the `computer` example from code, plus the SAP FI `InvoiceDocument` equivalent
- **`self` as the first parameter of every instance method** — what it refers to, why it is required, and the two equivalent calling forms (`obj.method()` vs `Class.method(obj)`)
- **`__init__()` — the initializer** — what a dunder (double-underscore) method is, why `__init__` fires automatically at object creation, and how to use it to set initial values
- **Constructor vs `__init__()` — they are not the same** — `__new__` creates the object; `__init__` fills it with values; why the distinction matters
- **Instance variables** — defined in `__init__` with `self.xxx`; unique per object; independent across instances
- **Class variables (static variables)** — defined at class level; shared by all objects; the shadow-variable pitfall
- **Static methods (`@staticmethod`)** — utility functions with no `self` or `cls`; validation helpers
- **Class methods (`@classmethod`)** — factory constructors that build objects from different input shapes (JSON dict, ACDOCA row)

## Why This Chapter Matters

Every piece of code in an AI pipeline that handles state is a class. The LLM client is an object. The retry handler is an object. Custom exceptions (see [Chapter 02](../02-exceptions/README.md)) are classes. Class-based threads (see [Chapter 01](../01-multithreading/README.md)) use `__init__` and `run` — the same pattern taught here.

Understanding classes also unlocks reading any third-party library. When you call `response = client.chat.completions.create(...)`, you are calling an instance method on an object. When you write `OpenAI(api_key=...)`, Python calls `__init__`. Everything in Python is an object created from some class.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: class anatomy, `__init__`, constructor distinction, instance vs class variables, all three method types, complete SAP FI pattern |
| [oop_demo.py](./oop_demo.py) | 7 runnable demos: basic class → `__init__` → instance variables → class variables → static methods → class methods → full `InvoiceDocument` |
| [oop_visualizer.html](./oop_visualizer.html) | Interactive: class anatomy explorer, object lifecycle step-through, instance vs class variable memory layout, method type comparison |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| `class` | Blueprint that defines variables (properties) and methods (behaviours) |
| Object / instance | One real thing created from a class — `com1 = computer()` |
| Method | Function defined inside a class; first param is always `self` |
| `self` | Reference to the specific object calling the method |
| Dunder method | Method surrounded by double underscores — `__init__`, `__str__`, `__new__` |
| `__init__` | Initializer — runs automatically on object creation; sets instance variables |
| Constructor | The actual object-creator — `__new__` in Python; different from `__init__` |
| Instance variable | `self.name = value` — belongs to one object; each object has its own copy |
| Class variable | Defined at class level — shared by all objects (also called static variable) |
| `@staticmethod` | Utility function inside a class — no `self`, no `cls`, no object required to call |
| `@classmethod` | Factory method — receives `cls`; builds objects from different input formats |
| Shadow variable | Instance variable that hides a class variable of the same name on one object |

## The Scenario

ABC Ltd's AI invoice classifier is refactored as an `InvoiceDocument` class:
- **Class variables** store `COMPANY_CODE = "1000"` and `HIGH_VALUE_THRESHOLD = 100_000.00` (shared across all invoices)
- **Instance variables** store `doc_number`, `vendor_id`, `amount`, `doc_type` (unique per invoice)
- **Instance method** `classify()` returns `"HIGH_VALUE"` or `"STANDARD"` based on `self.amount`
- **Static methods** `validate_amount()` and `is_valid_doc_type()` guard the input before accepting any invoice
- **Class methods** `from_dict()` and `from_acdoca_row()` build objects from an LLM API response or an ACDOCA table row respectively, without duplicating constructor argument mapping at every call site

## Open Questions

> **Doubt:** When you inherit from a class — for example, `class GoodInvoice(InvoiceDocument)` — does the child class inherit the class variables (`COMPANY_CODE`) and the static/class methods too? The answer is yes: class variables and all method types are inherited. The child can override any of them. This is covered in Chapter 05 — Inheritance.

> **Thread-safety:** `self.amount` and other instance variables are safe to read in parallel threads because each invoice is its own object. The class variable `HIGH_VALUE_THRESHOLD` is shared — if one thread modifies it mid-run, all threads see the change. See [Chapter 01 — Multithreading](../01-multithreading/theory.md) for the GIL discussion.

## Prerequisites

- Python basics: variables, loops, functions
- [Chapter 03 — Data Types](../03-data-types/README.md) — `dict`, `list`, and `set` are used throughout; understanding `dict.get()` and `list.append()` as method calls connects directly to instance methods

## Next Chapter

[Chapter 05 — Inheritance and Polymorphism](../05-inheritance/) — extending a class, overriding methods, `super()`, and why custom exceptions inherit from `Exception`.
