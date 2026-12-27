> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
> **Cross-chapter references:**
> - [Chapter 01 — Multithreading](../01-multithreading/theory.md): class-based threads (`class Hello(threading.Thread)`) used the exact `__init__` and `run` pattern explained here. That chapter assumed this knowledge; this chapter explains it from scratch.
> - [Chapter 02 — Exceptions](../02-exceptions/theory.md): custom exceptions (`class InvoiceClassificationError(Exception)`) are classes with `__init__`. The structured error data stored in `self.retry_after_seconds` is an instance variable.
> - [Chapter 03 — Data Types](../03-data-types/theory.md): `list.append()`, `dict.get()`, `set.add()` — those are instance methods on Python's built-in classes. Everything in Python is an object; every operation on a data type is a method call.

---

# 04 — Object-Oriented Programming: Classes, Objects, and Methods

## 1. The Problem Without Classes

Suppose your AI invoice classifier processes documents one at a time using loose variables:

```python
doc_number = "1800123456"
vendor_id = "V-1234"
amount = 15000.00
doc_type = "ZR"

def classify():
    if amount > 100_000:
        return "HIGH_VALUE"
    return "STANDARD"
```

This breaks the moment you need to handle two invoices at once. Which `amount` does `classify()` use? The global one — there is no concept of "this invoice's amount." When you add a second invoice, you need `amount2`, `classify2()`, and so on. At ten invoices it is unmanageable.

A class solves this by bundling the data and behaviour that belong together into one reusable unit.

---

## 2. What Is a Class? The Blueprint Analogy

A class is a **blueprint**. The blueprint describes what a thing looks like (its variables) and what it can do (its methods). The blueprint itself is not a real thing — it cannot be touched or used. Only when you *build* from the blueprint do you get something real.

> **Layman analogy:** An architect's floor plan is a class. Every flat built from that plan is an object. The plan is shared; each flat is independent. Setting fire to flat 3B does not affect flat 2A.

> **SAP FI context:** `class InvoiceDocument` is the design spec for a finance document. It says every invoice will have a document number, a vendor ID, and an amount. `inv = InvoiceDocument("1800123456", "V-1234", 15000.00)` is the actual document record for one specific invoice in the system.

```python
class computer:         # blueprint
    def config(self):
        print("i7, 16GB, 1TB")

com1 = computer()       # object 1 — a real laptop
com2 = computer()       # object 2 — another laptop, completely independent
```

---

## 3. What Is an Object?

An object is **one instance** created from a class. The word *instance* and *object* mean the same thing. You can create as many objects as you need from one class. Each occupies its own memory and operates independently.

```python
# Checking types
print(type(com1))   # <class '__main__.computer'>
print(type(42))     # <class 'int'>
```

Both `com1` and `42` are objects. `com1` is an instance of your `computer` class. `42` is an instance of Python's built-in `int` class. Everything in Python is an object created from some class.

---

## 4. Methods and `self`

A **method** is a function defined inside a class. The rule: the first parameter of every instance method is `self`.

`self` is a reference to **the specific object** the method is being called on. Without it, when you have `com1` and `com2`, Python has no way to know which object's data to use.

```python
class computer:
    def config(self):           # self = whichever object calls this
        print("i7, 16GB, 1TB")
```

> **Why the name `self`?** Python does not enforce the name — you could use `this` or `me`. But `self` is the universal convention in Python. Every Python developer immediately recognises it. Any other name will confuse your colleagues.

---

## 5. Two Equivalent Ways to Call a Method

Python provides a shorthand that hides `self` from the caller. Both forms below do exactly the same thing:

```python
com1 = computer()
com2 = computer()

# Form 1 — explicit: pass the object as the first argument manually
computer.config(com1)   # → "i7, 16GB, 1TB"
computer.config(com2)   # → "i7, 16GB, 1TB"

# Form 2 — shorthand: Python passes the object automatically as self
com1.config()           # → "i7, 16GB, 1TB"
com2.config()           # → "i7, 16GB, 1TB"
```

Behind the scenes, `com1.config()` is converted to `computer.config(com1)` by Python. The shorthand (Form 2) is what everyone uses in practice.

---

## 6. `__init__()` — The Initializer (Dunder Method)

The `config()` method above always prints the same hardcoded values. To give each object different data, you need `__init__`.

`__init__` is a **dunder method** (double-underscore before and after the name). Python calls it automatically every time a new object is created. Its job is to **initialise the object's variables** with starting values.

```python
class computer:
    def __init__(self):
        print("init called")     # proves it runs at creation time
        self.cpu = "i5"
        self.ram = "16GB"
        self.ssd = "1TB"

com1 = computer()   # prints "init called"
com2 = computer()   # prints "init called" again — once per object
```

You can also print `com1.cpu` → `"i5"` because `self.cpu` assigned the value to the object.

To allow different objects to have different values, accept the values as parameters:

```python
class computer:
    def __init__(self, cpu, ram, ssd):
        self.cpu = cpu
        self.ram = ram
        self.ssd = ssd

    def config(self):
        print("config:", self.cpu, self.ram, self.ssd)

com1 = computer("i5", "16GB", "512GB")
com2 = computer("i9", "96GB", "2TB")

com1.config()   # config: i5 16GB 512GB
com2.config()   # config: i9 96GB 2TB
```

---

## 7. Constructor vs `__init__()` — They Are Not the Same

When you write `Abc()`, Python internally runs **two** steps in sequence:

1. `__new__(cls)` — the **actual constructor**. Receives the *class* (not an instance) as `cls`. Allocates memory, creates a blank object, and returns it.
2. `__init__(self, ...)` — the **initializer**. Receives the blank object just created as `self`. Fills it with starting values.

You can prove the sequence by calling `__new__` directly:

```python
class Abc:
    def __init__(self):
        print("init called")

    def show(self):
        print("in show")

# Normal syntax — calls __new__ then __init__ automatically
obj1 = Abc()          # prints: "init called"
obj1.show()           # prints: "in show"

# Direct __new__ call — creates the object WITHOUT calling __init__
obj2 = Abc.__new__(Abc)   # no "init called" printed
obj2.show()               # still works — object exists, just not initialised
```

`__new__` takes the **class** as its argument (not `self`). It returns a new instance. `__init__` is then called on that instance automatically — unless you skip it by calling `__new__` directly.

**Writing your own `__new__`:**

You almost never need to override `__new__`. When you do (Singleton, immutable types, metaclasses), you must manually chain to the parent class's `__new__` and return the object:

```python
class Abc:
    def __new__(cls):
        print("constructor called")       # fires before __init__
        return super(Abc, cls).__new__(cls)   # allocate and return the object

    def __init__(self):
        print("init called")              # fires after __new__ returns

    def show(self):
        print("in show")

obj1 = Abc()   # constructor called → init called → obj1 ready
obj1.show()    # in show

obj2 = Abc.__new__(Abc)   # constructor called — but NOT init called
obj2.__init__()            # must call init manually if needed
obj2.show()
```

Output:
```
constructor called
init called
in show
constructor called
init called
in show
```

> **Why `super(Abc, cls).__new__(cls)`?** `super()` walks up the inheritance chain (covered in Chapter 05) to find the base class's `__new__`, which does the actual memory allocation. Without this `return`, `__new__` returns `None`, the object is never created, and calling any method on it raises `AttributeError: 'NoneType' object has no attribute 'show'`.

> **When to use `__new__`:** Almost never in everyday code. The legitimate use cases are:
> - **Singleton pattern** — make `__new__` return the same existing object instead of creating a new one, so the class only ever has one instance.
> - **Immutable type subclassing** — `str`, `int`, and `tuple` are immutable; their values must be set at allocation time, before `__init__` runs.
> - **Metaclasses** — advanced class creation control.
>
> For all normal classes, use `__init__`. The standard syntax `Abc()` is what you will use 99.9% of the time.

---

## 8. Dunder Methods — The Full Picture

Dunder methods are Python's mechanism for **operator overloading and built-in hooks**. You define them in your class and Python calls them at the right moment automatically.

The table below lists the most common ones. Each row is preceded by when Python calls it.

| Method | Python calls it when… | Example use |
|--------|----------------------|-------------|
| `__init__(self, ...)` | object is created | initialise instance variables |
| `__str__(self)` | `print(obj)` or `str(obj)` | human-readable string representation |
| `__repr__(self)` | REPL / debugger / `repr(obj)` | unambiguous developer representation |
| `__len__(self)` | `len(obj)` | custom length logic |
| `__eq__(self, other)` | `obj1 == obj2` | custom equality check |
| `__new__(cls, ...)` | before `__init__`, allocates memory | rarely overridden; the real constructor |

This chapter focuses on `__init__`. The others appear as needed in later chapters.

---

## 9. Instance Variables — Data Per Object

An **instance variable** is a variable that belongs to one specific object. Every object has its own independent copy. You create them inside `__init__` using `self.variable_name = value`.

```python
class InvoiceDocument:
    def __init__(self, doc_number: str, vendor_id: str, amount: float):
        self.doc_number = doc_number  # unique to this invoice
        self.vendor_id = vendor_id
        self.amount = amount

inv1 = InvoiceDocument("1800123456", "V-1234", 15_000.00)
inv2 = InvoiceDocument("1800123457", "V-9999", 250_000.00)

print(inv1.amount)   # 15000.0
print(inv2.amount)   # 250000.0
```

Modifying `inv1.amount` does not affect `inv2.amount`. They are stored in separate memory locations.

---

## 10. Class Variables (Static Variables) — Data Shared Across All Objects

A **class variable** is defined at class level, outside any method. It is shared by every object created from that class. All objects read from and write to the same location.

```python
class InvoiceDocument:
    COMPANY_CODE = "1000"               # shared — all invoices belong to company 1000
    FISCAL_YEAR = "2024"                # shared — all invoices for FY 2024
    VALID_DOC_TYPES = {"ZR", "DR", "KR"}  # shared — same validation rules for all

    def __init__(self, doc_number: str, vendor_id: str, amount: float):
        self.doc_number = doc_number    # instance variable — unique per invoice
        self.vendor_id = vendor_id
        self.amount = amount
```

Accessing a class variable:

```python
print(InvoiceDocument.COMPANY_CODE)    # "1000" — via class name (preferred)
print(inv1.COMPANY_CODE)               # "1000" — also works via instance
```

> **SAP FI context:** `COMPANY_CODE`, `FISCAL_YEAR`, and the set of valid document types are the same across every invoice processed in one pipeline run. They belong at class level. `doc_number`, `vendor_id`, and `amount` are unique per invoice — they belong at instance level.

---

## 11. Instance vs Class Variable: When to Use Each

The choice comes down to one question: **does every object need its own copy, or is one shared copy enough?**

The table below compares the two. Each row answers a specific "which one?" question.

| Question | Instance variable | Class variable |
|----------|-------------------|----------------|
| Where defined? | Inside `__init__`, using `self.name` | Inside class body, outside any method |
| Shared across objects? | No — each object has its own copy | Yes — one copy, shared by all |
| Changes affect other objects? | No | Yes — changing it changes it for everyone |
| Typical use | document number, amount, vendor ID | company code, fiscal year, validation constants |
| Access syntax | `self.name` (inside) / `obj.name` (outside) | `ClassName.name` (preferred) or `obj.name` |

> **Pitfall:** If you accidentally write `self.COMPANY_CODE = "2000"` on one object, Python creates a new instance variable on that object that *shadows* the class variable for that object only. The class variable remains unchanged. This is a common source of bugs — use `ClassName.variable` to access class variables.

---

## 12. Static Methods (`@staticmethod`)

A **static method** is a function that lives inside the class but is not tied to any object (`self`) or the class itself (`cls`). It is a utility function that logically belongs with the class.

Use `@staticmethod` for validation helpers, format converters, or pure functions where neither instance state nor class state is needed.

```python
class InvoiceDocument:
    @staticmethod
    def validate_amount(amount: float) -> bool:
        return isinstance(amount, (int, float)) and amount > 0

    @staticmethod
    def is_valid_doc_type(doc_type: str) -> bool:
        return doc_type in {"ZR", "DR", "KR"}
```

Calling a static method — no object required:

```python
InvoiceDocument.validate_amount(15_000.00)   # True
InvoiceDocument.validate_amount(-500.00)      # False
InvoiceDocument.is_valid_doc_type("ZR")       # True
```

> **SAP FI context:** Before posting an invoice to ACDOCA, you validate the amount and document type. These validations do not depend on any specific invoice object — they are pure logic. Static methods are the right place for them.

---

## 13. Class Methods (`@classmethod`)

A **class method** receives the class itself as its first argument (`cls` instead of `self`). Its most common use is as an **alternative constructor** — a way to build an object from a different input shape.

```python
class InvoiceDocument:
    def __init__(self, doc_number: str, vendor_id: str, amount: float, doc_type: str):
        self.doc_number = doc_number
        self.vendor_id = vendor_id
        self.amount = amount
        self.doc_type = doc_type

    @classmethod
    def from_dict(cls, data: dict) -> "InvoiceDocument":
        # LLM API responses arrive as dicts — this factory builds the object directly
        return cls(
            data["doc_number"],
            data["vendor_id"],
            data["amount"],
            data["doc_type"],
        )

    @classmethod
    def from_acdoca_row(cls, row: dict) -> "InvoiceDocument":
        # ACDOCA query results use different field names
        return cls(
            row["BELNR"],
            row["LIFNR"],
            float(row["WRBTR"]),
            row["BLART"],
        )
```

Usage:

```python
# From an LLM API response (dict with clean keys)
llm_response = {"doc_number": "1800123456", "vendor_id": "V-1234", "amount": 15000.0, "doc_type": "ZR"}
inv = InvoiceDocument.from_dict(llm_response)

# From an ACDOCA table row (dict with SAP technical field names)
acdoca_row = {"BELNR": "1800123457", "LIFNR": "V-9999", "WRBTR": "250000.00", "BLART": "DR"}
inv2 = InvoiceDocument.from_acdoca_row(acdoca_row)
```

Both produce a fully initialised `InvoiceDocument` object, but each handles a different input format.

---

## 14. All Method Types Compared

The table below summarises the three method types. Read the "First parameter" and "Has access to" columns to understand when each applies.

| Aspect | Instance method | Static method | Class method |
|--------|----------------|---------------|--------------|
| Decorator | (none) | `@staticmethod` | `@classmethod` |
| First parameter | `self` (the object) | (none) | `cls` (the class) |
| Has access to instance state? | Yes | No | No |
| Has access to class state? | Yes (via `self.__class__` or `ClassName`) | No | Yes (via `cls`) |
| Typical use | business logic that reads/writes object data | pure utility/validation functions | alternative constructors, factory methods |
| Call syntax | `obj.method()` | `ClassName.method()` | `ClassName.method()` |

---

## 15. SAP FI Pattern: Complete `InvoiceDocument` Class

The class below combines every concept from this chapter. It models one invoice document flowing through ABC Ltd's AI classifier pipeline.

```python
class InvoiceDocument:
    # Class variables — same for every invoice in this pipeline run
    COMPANY_CODE = "1000"
    FISCAL_YEAR = "2024"
    HIGH_VALUE_THRESHOLD = 100_000.00

    def __init__(self, doc_number: str, vendor_id: str, amount: float, doc_type: str):
        # Instance variables — unique per invoice
        self.doc_number = doc_number
        self.vendor_id = vendor_id
        self.amount = amount
        self.doc_type = doc_type

    # ----- Instance methods: business logic that reads self -----

    def classify(self) -> str:
        if self.amount > InvoiceDocument.HIGH_VALUE_THRESHOLD:
            return "HIGH_VALUE"
        return "STANDARD"

    def to_dict(self) -> dict:
        return {
            "doc_number": self.doc_number,
            "vendor_id": self.vendor_id,
            "amount": self.amount,
            "doc_type": self.doc_type,
            "classification": self.classify(),
            "company_code": InvoiceDocument.COMPANY_CODE,
        }

    def __str__(self) -> str:
        return f"InvoiceDocument({self.doc_number}, {self.vendor_id}, {self.amount})"

    # ----- Static methods: pure validation, no object needed -----

    @staticmethod
    def validate_amount(amount: float) -> bool:
        return isinstance(amount, (int, float)) and amount > 0

    @staticmethod
    def is_valid_doc_type(doc_type: str) -> bool:
        return doc_type in {"ZR", "DR", "KR"}

    # ----- Class methods: alternative constructors -----

    @classmethod
    def from_dict(cls, data: dict) -> "InvoiceDocument":
        return cls(data["doc_number"], data["vendor_id"], data["amount"], data["doc_type"])

    @classmethod
    def from_acdoca_row(cls, row: dict) -> "InvoiceDocument":
        return cls(row["BELNR"], row["LIFNR"], float(row["WRBTR"]), row["BLART"])


# --- Using the class ---

inv1 = InvoiceDocument("1800123456", "V-1234", 15_000.00, "ZR")
inv2 = InvoiceDocument("1800123457", "V-9999", 250_000.00, "DR")

print(inv1.classify())      # STANDARD
print(inv2.classify())      # HIGH_VALUE

print(InvoiceDocument.COMPANY_CODE)         # 1000  — class variable
print(InvoiceDocument.validate_amount(-5))  # False — static method

llm_response = {"doc_number": "1800123458", "vendor_id": "V-5555", "amount": 8_500.00, "doc_type": "KR"}
inv3 = InvoiceDocument.from_dict(llm_response)
print(inv3)                 # InvoiceDocument(1800123458, V-5555, 8500.0)
```

> **Thread-safety note:** The instance variables on each `InvoiceDocument` object (`self.amount`, etc.) are safe to read in parallel threads because each invoice has its own object in memory. The class variable `HIGH_VALUE_THRESHOLD` is shared — if one thread modifies it while another is reading it, you have a race condition. See [Chapter 01 — Multithreading](../01-multithreading/theory.md) for the full GIL discussion.

---

## 16. Summary

| Concept | One-line rule |
|---------|---------------|
| Class | Blueprint — defines structure and behaviour |
| Object / instance | One real thing built from the blueprint |
| Method | Function inside a class; first param is `self` |
| `self` | Reference to the specific object calling the method |
| `__init__` | Dunder method — initialises instance variables on creation |
| Constructor vs `__init__` | `__new__` creates the object; `__init__` fills it with values |
| Instance variable | `self.name` — belongs to one object, unique per instance |
| Class variable | Defined at class level — shared by all objects |
| `@staticmethod` | Utility function — no `self`, no `cls`, no object needed |
| `@classmethod` | Factory/constructor — receives `cls`, builds objects from different input shapes |

---

## SAP Landscape Mapping

The table below shows where every concept in this chapter appears in production SAP agent code. File paths are relative to the repo root; look up the class name to see the exact implementation.

This section lists pointers only — no production code. Full code comparisons with copy-pasteable SAP snippets are in `Agent-Fundamentals-draft/CH-python-oop/sap-mapping.md` (SAP internal repo only).

| Concept from this chapter | SAP agent file | Class / pattern |
|--------------------------|---------------|-----------------|
| Class variable (shared constant) | `fi_check_agent_ext/app/agent.py` | `FIConsistencyAgent.MODEL_NAME`, `FIConsistencyAgent.SUPPORTED_CONTENT_TYPES` |
| `__init__` loading from environment | `fi_check_agent_ext/app/connectivity.py` | `S4Connector.__init__` reads `ODATA_USERNAME`, `ODATA_PASSWORD`, builds `Authorization` header |
| `__init__` wiring dependencies | `fi_check_agent_ext/app/agent.py` | `FIConsistencyAgent.__init__` builds `ChatLiteLLM`, `MemorySaver`, `create_react_agent` |
| Instance method | `fi_check_agent_ext/app/connectivity.py` | `S4Connector.get()`, `S4Connector.post()` — called on a connector object |
| `@staticmethod` | `fi_check_agent_ext/app/connectivity.py` | Helper functions for building request kwargs and parsing OData errors |
| `@classmethod` as alternative constructor | `fi_check_agent_ext/app/agent.py` | `FIConsistencyAgent._build_graph_with_tools()` — builds a new LangGraph graph from extra tools |
| `@dataclass` (modern `__init__` replacement) | `fi_check_agent_ext/app/agent.py` | `ConversationContext`, `AgentResponse` — fields declared as type annotations |
| `@dataclass` with `field()` | `fi_check_agent_ext/app/metering.py` | `StepCounter` — `field(default_factory=list)` for the `steps` list |
| `@property` with getter/setter | `fi_check_agent_ext/app/metering.py` | `MeteringContext.claims`, `MeteringContext.origin` |
| `Enum` class | `fi_check_agent_ext/app/metering.py` | `StepType(Enum)` — `REASONING`, `TOOL_CALL`, `FORMAT_RESPONSE` |

> **Note on `@dataclass`:** The tutorial covers manual `__init__`. In production SAP agents, data-holding classes (state, response wrappers) use `@dataclass` from Python's `dataclasses` module. It generates `__init__`, `__repr__`, and `__eq__` automatically. This is the same concept; `@dataclass` is just the modern shortcut.

---

## References

- [Python Data Model — `__init__` and `__new__`](https://docs.python.org/3/reference/datamodel.html)
- [Python — Classes tutorial](https://docs.python.org/3/tutorial/classes.html)
- [Real Python — Python Classes](https://realpython.com/python3-object-oriented-programming/)
- [Real Python — `@dataclass`](https://realpython.com/python-data-classes/)
- [Real Python — `@property`](https://realpython.com/python-property/)
- [Chapter 01 — Multithreading](../01-multithreading/theory.md): class-based threads (`class Hello(threading.Thread)`) uses this OOP pattern
- [Chapter 02 — Exceptions](../02-exceptions/theory.md): custom exceptions are classes — `InvoiceClassificationError.__init__` stores structured data as instance variables
- [Chapter 03 — Data Types](../03-data-types/theory.md): `list.append()`, `dict.get()`, `set.add()` are instance methods on Python's built-in classes
