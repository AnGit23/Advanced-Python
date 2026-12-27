# Chapter 06 — Polymorphism via Duck Typing

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
>
> **Cross-references:**
> - Instance methods (`build(self)`) introduced in [Chapter 04 — OOP](../04-oop/theory.md)
> - Inheritance-based polymorphism (child overrides parent method) covered in [Chapter 05 — Inheritance](../05-inheritance/theory.md)
> - Abstract Base Classes — the formal way to enforce duck typing contracts — Chapter 07

---

## 1. What Is Polymorphism?

**Polymorphism** = poly (many) + morphism (forms). One entity — a function, a parameter, a variable — can work with objects of different types, as long as those objects provide the right behaviour.

You already saw one form of polymorphism in [Chapter 05](../05-inheritance/theory.md): a child class overrides a parent method and the same call produces different output depending on which object you hold. That form relies on inheritance.

Duck typing is a **different form** that does **not require inheritance**.

---

## 2. Duck Typing — the Core Idea

> **"If a bird quacks like a duck, it is a duck."**

Python does not check the class of an object when you call a method. It only checks whether the object **has** the method you are calling. If it does — it works. If it does not — `AttributeError`.

Laptop and Desktop are unrelated classes. They share no parent (beyond the implicit `object`). But they both define `build()`. When a function calls `machine.build()`, Python does not ask *"is `machine` a Laptop?"* — it asks *"does `machine` have `build()`?"*

| Class | Has `build()`? | Passes duck test? |
|-------|---------------|-------------------|
| `Laptop` | Yes | ✓ duck |
| `Desktop` | Yes | ✓ duck |
| `Tablet` | No (`open_pdf` only) | ✗ not a duck |

---

## 3. The Tutorial Example

```python
class Laptop:       # #Duck — has build()
    def build(self):
        print("Laptop builds")

class Desktop:      # #crow — also has build()
    def build(self):
        print("Desktop builds")

class Alien:
    def code(self, machine: Laptop):   # type hint is NOT enforced
        print("Alien Building..")
        machine.build()
```

`navin.code(beast)` where `beast = Desktop()` works even though the type hint says `Laptop`. Python sees that `beast` has `build()` and calls it. `Desktop` is a duck.

---

## 4. Type Hints Are Not Enforcement

The `: Laptop` annotation in `def code(self, machine: Laptop)` is **documentation**, not a contract. Python ignores it at runtime.

```python
navin.code(beast)   # beast is Desktop, hint says Laptop — no error
```

> This is a fundamental Python design choice: type hints are for static analysis tools (mypy, pyright, IDEs) and human readers. The runtime never rejects an object because it has the wrong type. If you want enforcement, use Abstract Base Classes (Chapter 07) or `isinstance()` guards.

---

## 5. When Duck Typing Fails

```python
class Tablet:
    def open_pdf(self):   # no build() — not a duck
        print("Opening PDF")

lenovo_tab = Tablet()
navin.code(lenovo_tab)   # AttributeError: 'Tablet' has no attribute 'build'
```

The error is not *"wrong type"* — it is *"missing attribute"*. Python never checked the class name. It looked for `build`, did not find it, and raised `AttributeError`.

---

## 6. The Implicit Contract

Duck typing defines an **implicit interface**: any class that wants to be used as a "machine" in `Alien.code()` must have a `build()` method with no extra required arguments (beyond `self`).

| Formal interface (Java / C#) | Duck typing (Python) |
|-------------------------------|----------------------|
| `implements Buildable` checked at compile time | No declaration — checked at call time |
| Violation = compile error | Violation = `AttributeError` at runtime |
| Rigid — only declared types accepted | Flexible — any class with the method works |

Python chose flexibility. The trade-off is that errors surface at runtime rather than compile time.

---

## 7. `hasattr()` for Safe Duck Typing

When you are not in control of what gets passed in, check before calling:

```python
def build_it(machine):
    if hasattr(machine, "build"):
        machine.build()
    else:
        print(f"{type(machine).__name__} cannot build — skipping")
```

This converts a potential `AttributeError` crash into a handled condition.

---

## 8. SAP FI Example — Document Posting

ABC Ltd's AI pipeline receives different document types. All of them must be postable. With duck typing, the posting function does not care which document type it receives — it only cares that the object has `post()`.

```python
class InvoiceDocument:
    def __init__(self, doc_number, amount):
        self.doc_number = doc_number
        self.amount = amount

    def post(self):
        print(f"InvoiceDocument {self.doc_number}: posting EUR {self.amount:,.2f} to ACDOCA")

class PaymentDocument:
    def __init__(self, doc_number, payment_method):
        self.doc_number = doc_number
        self.payment_method = payment_method

    def post(self):
        print(f"PaymentDocument {self.doc_number}: clearing via {self.payment_method}")

class JournalEntry:
    def __init__(self, doc_number, description):
        self.doc_number = doc_number
        self.description = description

    def post(self):
        print(f"JournalEntry {self.doc_number}: manual posting — {self.description}")
```

A posting agent calls `doc.post()` for each document in a batch:

```python
def post_all(documents):
    for doc in documents:
        doc.post()   # duck typing: works for any class that has post()
```

`post_all` accepts a list mixing `InvoiceDocument`, `PaymentDocument`, and `JournalEntry` objects freely — no inheritance relationship required between them.

---

## 9. Duck Typing vs Inheritance Polymorphism

Both produce "one call, different behaviour". The difference is **how the relationship is expressed**.

| | Duck typing | Inheritance polymorphism |
|---|-------------|--------------------------|
| Relationship | None required — only the method name must match | Child inherits from a common parent |
| Flexibility | Any unrelated class can join — just add the method | Must be in the inheritance tree |
| Safety | Error is at runtime (AttributeError) | Parent can enforce the interface (see Chapter 07) |
| When to use | Loose collaboration between independent classes | "IS-A" relationships where a formal hierarchy makes sense |

> In practice, Python codebases mix both. Framework base classes (like `threading.Thread` from [Chapter 01](../01-multithreading/theory.md)) use inheritance; utility functions that accept "anything with a `read()` method" use duck typing.

---

## 10. SAP FI — Classifier Duck Typing

The AI classifier pipeline uses duck typing to swap LLM backends without changing the calling code.

```python
class OpenAIClassifier:
    def classify(self, doc_text: str) -> str:
        # calls OpenAI API
        return "HIGH_VALUE"

class AnthropicClassifier:
    def classify(self, doc_text: str) -> str:
        # calls Anthropic API
        return "STANDARD"

class RuleBasedClassifier:
    def classify(self, doc_text: str) -> str:
        # regex rules, no LLM
        return "STANDARD"

def run_classification_pipeline(classifier, documents):
    for doc in documents:
        result = classifier.classify(doc["text"])
        print(f"{doc['doc_number']}: {result}")
```

`run_classification_pipeline` works with all three classifiers. No inheritance. No base class. Only the shared method name `classify(doc_text)` — the duck test.

---

## 11. Summary

| Concept | Key Point |
|---------|-----------|
| Polymorphism | One interface, multiple behaviours depending on the object |
| Duck typing | Python checks for the **method**, not the **class** |
| Type hints | Documentation only — not enforced at runtime |
| `AttributeError` | What you get when the duck test fails |
| `hasattr()` | Safe way to test before calling an optional method |
| When to use | Loose coupling between independent classes; LLM/backend swapping |

> **One rule to remember:** if it has the method you need, it works. If it doesn't, it crashes. Write the implicit contract clearly in a docstring or type hint so callers know what methods they must implement.
