> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
> **Cross-chapter references:**
> - [Chapter 04 — OOP: Classes and Objects](../04-oop/theory.md): `__init__`, `self`, instance variables, and `super()` in `__new__` are prerequisites for this chapter.
> - [Chapter 01 — Multithreading](../01-multithreading/theory.md): `class Hello(threading.Thread)` is single-level inheritance — `Hello` inherits the thread machinery from `Thread` and overrides `run()`.
> - [Chapter 02 — Exceptions](../02-exceptions/theory.md): `class InvoiceClassificationError(Exception)` is single-level inheritance — every custom exception is a child of `Exception`.

---

# 05 — Inheritance: Reusing and Extending Classes

## 1. What Is Inheritance?

Inheritance lets a class **reuse** everything from an existing class and **extend** it with new behaviour. The existing class is the **parent** (also called base or superclass). The new class is the **child** (also called derived or subclass).

The relationship inheritance expresses is **IS-A**: a `InvoiceDocument` IS-A `BaseDocument`. A `GoodInvoice` IS-A `InvoiceDocument`. An `InvoiceClassificationError` IS-A `Exception`.

Without inheritance, every new document type would copy-paste the same `doc_number`, `posting_date`, `validate()`, and `to_dict()` logic. With inheritance, that logic lives once in `BaseDocument` and all document types share it automatically.

> **Layman analogy:** A `smartphone` IS-A `phone`. It inherits the ability to make calls, but adds camera, GPS, and app store. You don't redesign the entire phone — you extend it.

---

## 2. The Syntax

```python
class Parent:
    pass

class Child(Parent):   # Child inherits everything from Parent
    pass
```

The parent class name goes in parentheses after the child class name. That's the entire syntax.

---

## 3. Types of Inheritance

The diagram below shows the three forms you will use. Each row is a different shape.

| Type | Shape | Description |
|------|-------|-------------|
| Single level | A → B | B inherits from A directly |
| Multi-level | A → B → C | C inherits from B which inherits from A — a chain |
| Multiple | A + B → C | C inherits from both A and B simultaneously |

**Single level:**
```
Class A
  ↓
Class B
```

**Multi-level:**
```
Class A
  ↓
Class B
  ↓
Class C
```

**Multiple:**
```
Class A    Class B
     ↘   ↙
     Class C
```

---

## 4. Single Level Inheritance — What the Child Inherits

A child class automatically has access to all methods and class variables from the parent. No extra code is needed.

```python
class A:
    def __init__(self):
        print("in A init")

    def f1(self):
        print("f1 works")


class B(A):
    def __init__(self):
        print("in B init")

    def f2(self):
        print("f2 works")


obj1 = B()      # B's __init__ runs — prints "in B init"
obj1.f1()       # f1 is defined in A, but B inherits it → "f1 works"
obj1.f2()       # f2 is B's own method → "f2 works"
```

`B` has its own `__init__` and `f2`, and inherits `f1` from `A` without writing it.

---

## 5. The `__init__` Gotcha — Parent's Init Is NOT Called Automatically

When the child defines its own `__init__`, Python uses the child's version **instead of** the parent's. The parent's `__init__` is silently skipped.

```python
class A:
    def __init__(self):
        print("in A init")   # never prints when B overrides __init__

class B(A):
    def __init__(self):
        print("in B init")

obj1 = B()
# Output: "in B init"   ← "in A init" is NOT printed
```

This is usually a bug. If `A.__init__` sets up important instance variables (`self.doc_number`, `self.posting_date`, etc.), those variables will be missing on the child object because A's init never ran.

The fix: call `super().__init__()` explicitly.

---

## 6. `super()` — The Bridge to the Parent

`super()` returns a proxy that calls the **next class in the Method Resolution Order** (MRO — explained in Section 10). In practice, for a child with one parent, `super()` means "the parent class."

```python
class A:
    def __init__(self):
        print("in A init")

    def f1(self):
        print("f1 works")


class B(A):
    def __init__(self):
        super().__init__()   # calls A's __init__ first
        print("in B init")

    def f2(self):
        super().f1()         # calls A's f1 from inside B's f2
        print("f2 works")


obj1 = B()      # "in A init" then "in B init"
obj1.f2()       # "f1 works" then "f2 works"
```

Order of output:
```
in A init
in B init
f1 works
f2 works
```

> **Rule:** Whenever the child's `__init__` accepts arguments that the parent also needs, call `super().__init__(those_args)` as the first line. This ensures the parent sets up its instance variables before the child adds its own.

---

## 7. `super()` With Arguments

When `__init__` accepts parameters, pass the relevant ones up:

```python
class BaseDocument:
    def __init__(self, doc_number: str, posting_date: str):
        self.doc_number = doc_number
        self.posting_date = posting_date

    def validate(self) -> bool:
        return bool(self.doc_number) and bool(self.posting_date)


class InvoiceDocument(BaseDocument):
    def __init__(self, doc_number: str, posting_date: str, vendor_id: str, amount: float):
        super().__init__(doc_number, posting_date)   # parent takes these two
        self.vendor_id = vendor_id                   # child adds these two
        self.amount = amount

    def classify(self) -> str:
        return "HIGH_VALUE" if self.amount > 100_000 else "STANDARD"
```

`InvoiceDocument` gets `doc_number`, `posting_date`, `vendor_id`, and `amount`. The parent sets up the first two; the child sets up the rest. `validate()` works on `InvoiceDocument` objects without being re-implemented.

---

## 8. Multi-level Inheritance — The Chain

A child can itself be a parent. `super()` always calls the next class in the MRO chain, so each level's `__init__` runs in order from top to bottom.

```python
class A:
    def __init__(self):
        print("A init")
    def feature_a(self):
        print("feature A")

class B(A):
    def __init__(self):
        super().__init__()   # → A.__init__
        print("B init")
    def feature_b(self):
        print("feature B")

class C(B):
    def __init__(self):
        super().__init__()   # → B.__init__ (which calls A.__init__)
        print("C init")
    def feature_c(self):
        print("feature C")


obj = C()
# Output:
# A init
# B init
# C init

obj.feature_a()   # inherited from A
obj.feature_b()   # inherited from B
obj.feature_c()   # C's own
```

> **SAP FI context:** `BaseDocument` → `InvoiceDocument` → `VendorInvoice`. Each level adds specificity: `BaseDocument` has doc number and date; `InvoiceDocument` adds vendor ID and amount; `VendorInvoice` adds payment terms and bank details.

---

## 9. Multiple Inheritance — Inheriting From Two Parents

A class can inherit from more than one parent simultaneously:

```python
class A:
    def feature_a(self):
        print("feature A")

class B:
    def feature_b(self):
        print("feature B")

class C(A, B):        # C gets everything from both A and B
    def feature_c(self):
        print("feature C")


obj = C()
obj.feature_a()   # from A
obj.feature_b()   # from B
obj.feature_c()   # C's own
```

> **SAP FI context:** `class AuditedInvoice(InvoiceDocument, AuditMixin)` combines the full invoice logic from `InvoiceDocument` with audit-trail methods (`log_change`, `get_audit_history`) from a separate `AuditMixin` class.

---

## 10. Method Resolution Order (MRO)

When two parent classes define a method with the same name, Python needs a rule to decide which one runs. That rule is the **Method Resolution Order (MRO)**.

**The rule:** Python searches classes from **left to right** in the inheritance list, then up to their parents, in the order called the **C3 linearization**. The first class in that order that defines the method is the one used.

```python
class A:
    def hello(self):
        print("A.hello")

class B(A):
    def hello(self):
        print("B.hello")

class C(A):
    def hello(self):
        print("C.hello")

class D(B, C):   # multiple inheritance: B listed before C
    pass

D().hello()          # → "B.hello" (B comes before C in D's MRO)
print(D.__mro__)     # (<class D>, <class B>, <class C>, <class A>, <class object>)
print(D.mro())       # same, as a list
```

You can always inspect the MRO: `ClassName.__mro__` or `ClassName.mro()`.

> **The rule in plain words:** "Look at me first, then follow the class list left to right, then go up to their shared ancestors." This is the C3 linearization and it always produces a consistent, predictable order.

---

## 11. The Diamond Problem

The diamond problem arises when two parents both inherit from the same grandparent. Without MRO, calling the grandparent's method could happen twice or in an undefined order.

```
     A
    / \
   B   C
    \ /
     D
```

```python
class A:
    def hello(self):
        print("A.hello")

class B(A):
    pass

class C(A):
    pass

class D(B, C):
    pass

D().hello()
# MRO: D → B → C → A → object
# A.hello runs ONCE, in the right place
```

Python's MRO guarantees `A.hello` is called exactly once, after B and C have had their chance. Without MRO, `A.hello` could be called twice (once via B's path, once via C's), which is the diamond problem's classic failure.

---

## 12. Every Class in Python Is a Child Class

Even a class with no explicit parent inherits from `object`:

```python
class computer:
    pass

print(computer.__mro__)
# (<class 'computer'>, <class 'object'>)
```

`object` is the root of every class hierarchy in Python. It provides the default implementations of `__str__`, `__repr__`, `__eq__`, `__new__`, and others. When you call `print(obj)` and haven't defined `__str__`, the `object.__str__` implementation runs (the default `<__main__.computer object at 0x...>`).

This is what the transcript means by "every class in Python is a child class" — there is no class that does not inherit from `object`.

---

## 13. SAP FI Pattern: `BaseDocument` Hierarchy

The class hierarchy below models ABC Ltd's document types. Each level adds specificity without duplicating the base logic.

```python
class BaseDocument:
    COMPANY_CODE = "1000"

    def __init__(self, doc_number: str, posting_date: str):
        self.doc_number = doc_number
        self.posting_date = posting_date

    def validate(self) -> bool:
        return bool(self.doc_number) and bool(self.posting_date)

    def to_dict(self) -> dict:
        return {
            "doc_number": self.doc_number,
            "posting_date": self.posting_date,
            "company_code": BaseDocument.COMPANY_CODE,
        }

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.doc_number}, {self.posting_date})"


class InvoiceDocument(BaseDocument):
    def __init__(self, doc_number: str, posting_date: str, vendor_id: str, amount: float):
        super().__init__(doc_number, posting_date)   # parent sets doc_number, posting_date
        self.vendor_id = vendor_id
        self.amount = amount

    def classify(self) -> str:
        return "HIGH_VALUE" if self.amount > 100_000 else "STANDARD"

    def to_dict(self) -> dict:
        d = super().to_dict()           # get parent's fields
        d.update({"vendor_id": self.vendor_id, "amount": self.amount,
                  "classification": self.classify()})
        return d


class PaymentDocument(BaseDocument):
    def __init__(self, doc_number: str, posting_date: str, payment_method: str, amount: float):
        super().__init__(doc_number, posting_date)
        self.payment_method = payment_method
        self.amount = amount

    def to_dict(self) -> dict:
        d = super().to_dict()
        d.update({"payment_method": self.payment_method, "amount": self.amount})
        return d


class AuditMixin:
    """Adds audit-trail capability to any document class."""
    def log_change(self, field: str, old_val, new_val):
        print(f"  AUDIT: {self.doc_number} | {field}: {old_val!r} → {new_val!r}")


class AuditedInvoice(InvoiceDocument, AuditMixin):
    """Multiple inheritance: full invoice + audit trail."""
    pass
```

Usage:

```python
inv = InvoiceDocument("1800123456", "2024-01-15", "V-1234", 250_000.00)
print(inv)                # InvoiceDocument(1800123456, 2024-01-15)
print(inv.validate())     # True — inherited from BaseDocument
print(inv.classify())     # HIGH_VALUE
print(inv.to_dict())      # all fields including parent fields

pay = PaymentDocument("1500000001", "2024-01-15", "SEPA", 250_000.00)
print(pay.validate())     # True — same inherited method

audited = AuditedInvoice("1800123457", "2024-01-15", "V-9999", 15_000.00)
audited.log_change("vendor_id", "V-9999", "V-8888")
# AUDIT: 1800123457 | vendor_id: 'V-9999' → 'V-8888'

print(AuditedInvoice.__mro__)
# AuditedInvoice → InvoiceDocument → BaseDocument → AuditMixin → object
```

---

## 14. `isinstance()` and `issubclass()` — Checking Inheritance

```python
print(isinstance(inv, InvoiceDocument))   # True
print(isinstance(inv, BaseDocument))      # True — IS-A relationship
print(isinstance(inv, PaymentDocument))   # False

print(issubclass(InvoiceDocument, BaseDocument))   # True
print(issubclass(BaseDocument, object))            # True — always
```

`isinstance` checks if an object is an instance of a class or any of its ancestors. This is why `except Exception` in [Chapter 02](../02-exceptions/theory.md) catches every exception: all exception types are subclasses of `Exception`, so `isinstance(err, Exception)` is true for all of them.

---

## 15. Summary

| Concept | One-line rule |
|---------|---------------|
| Inheritance | Child gets all parent methods and class variables automatically |
| `class B(A):` | B inherits from A (single level) |
| `class C(A, B):` | C inherits from both A and B (multiple) |
| IS-A | The correct test: use inheritance only when child IS genuinely a kind of parent |
| `__init__` override | Parent's `__init__` is NOT called automatically — must use `super()` |
| `super()` | Calls the next class in MRO; use in `__init__` and any overridden method |
| MRO | Left-to-right in inheritance list, then up to ancestors — determines method lookup order |
| Diamond problem | MRO guarantees a shared ancestor's method runs exactly once |
| `object` | Root of all classes — every class in Python is a child class |
| `isinstance(obj, Cls)` | True if obj is an instance of Cls or any subclass |
| `issubclass(A, B)` | True if A inherits from B (directly or via chain) |

---

## SAP Landscape Mapping

The table below shows where every inheritance concept from this chapter appears in production SAP agent code. File paths are relative to the repo root.

Full code comparisons with SAP production snippets are in `Agent-Fundamentals-draft/CH-python-oop/sap-mapping.md` (SAP internal repo only).

| Concept from this chapter | SAP agent file | Class / pattern |
|--------------------------|---------------|-----------------|
| Single-level inheritance | `fi_check_agent_ext/app/agent_executor.py` | `AgentExecutor(AgentExecutor)` — child inherits the A2A protocol interface from `a2a.server.agent_execution.AgentExecutor` |
| Single-level, different child name | `fca-orchestrator/app/agent_executor.py` | `FCAOrchestratorExecutor(BaseAgentExecutor)` — same parent, child named to reflect its role |
| Middleware inheritance | `memo-record-agent/app/middleware/request_context.py` | `RequestContextMiddleware(BaseHTTPMiddleware)` — child only overrides `dispatch()` |
| Overriding a method (`execute`) | All five executor files | All override `execute(context, event_queue)` — the abstract method from the A2A base class |
| `super().__init__()` | Not explicitly called in SAP executors | Parent has no state to initialise — only an abstract contract. `super()` is used when the parent's `__init__` creates instance variables the child needs. |
| `isinstance()` and `issubclass()` | LangChain / A2A internals | A2A server calls `isinstance(executor, AgentExecutor)` to verify the executor before registering it |
| Every class inherits from `object` | Everywhere | `FIConsistencyAgent.__mro__` ends with `object` |

> **The SAP inheritance pattern in one sentence:** Every agent executor is a child of `BaseAgentExecutor` (from the A2A SDK). The child's only job is to override `execute()` with the specific agent's business logic. The parent handles the A2A protocol boilerplate.

---

## References

- [Python Data Model — MRO](https://docs.python.org/3/reference/datamodel.html#customizing-class-creation)
- [Python — super() documentation](https://docs.python.org/3/library/functions.html#super)
- [Real Python — Inheritance and Composition](https://realpython.com/inheritance-composition-python/)
- [Real Python — super() guide](https://realpython.com/python-super/)
- [Chapter 04 — OOP](../04-oop/theory.md): `__init__`, `self`, instance variables — prerequisites for this chapter
- [Chapter 01 — Multithreading](../01-multithreading/theory.md): `class Hello(threading.Thread)` is single-level inheritance
- [Chapter 02 — Exceptions](../02-exceptions/theory.md): `class InvoiceClassificationError(Exception)` is single-level inheritance; the `except Exception` catch-all works because of `isinstance` + inheritance
