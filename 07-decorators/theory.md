# Chapter 07 — Decorators, `*args`, and `**kwargs`

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/watch?v=vAFl6tvrxOo&list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek&index=39)
>
> **Cross-references:**
> - Functions as first-class objects — prerequisite; also used in [Chapter 06 — Duck Typing](../06-polymorphism/theory.md) (passing functions like objects)
> - `@staticmethod` and `@classmethod` — decorator syntax first seen in [Chapter 04 — OOP](../04-oop/theory.md)
> - `@tool` in LangChain agent code — Section 10 of this chapter explains the connection

---

## 1. Functions Are First-Class Objects

In Python, a function is an object. You can store it in a variable, pass it as an argument, return it from another function, and assign it a new name — all the same things you do with integers or strings.

```python
def add(a, b):
    return a + b

operation = add          # assign function to a variable
operation(3, 4)          # → 7

def run(func, x, y):     # accept function as argument
    return func(x, y)

run(add, 3, 4)           # → 7
```

This is the foundation that makes decorators possible.

---

## 2. What Is a Decorator?

A decorator is a **function that takes a function and returns a function**. The returned function (conventionally named `wrap`) adds behaviour before, after, or around the original function.

```python
def log_deco(func):         # takes a function
    def wrap(*args):
        print("values ", args)
        result = func(*args)
        print("Result ", result)
        return result
    return wrap             # returns a new function
```

`log_deco` does not call `func` itself. It returns `wrap` — a new function that, whenever called, will log the arguments, run `func`, log the result, and return it.

---

## 3. Applying a Decorator Manually

```python
def divide(a, b):
    return a / b

divide = log_deco(divide)   # wrap divide with log_deco
```

After this line, `divide` no longer points to the original function — it points to `wrap`, which calls the original internally. Every call to `divide(8, 20)` now goes through `wrap` first.

---

## 4. The `@` Syntax — Shorthand

`@log_deco` placed above a `def` is exactly equivalent to `divide = log_deco(divide)`. It is syntax sugar — nothing more.

```python
@log_deco
def divide(a, b):
    return a / b
```

This is identical to the manual form above. Python applies `log_deco` at the moment the `def` runs (at import time, before any call).

---

## 5. `*args` — Variable Positional Arguments

`*args` in a function signature collects **all positional arguments** that are not explicitly named into a **tuple**.

```python
def show(*args):
    print(type(args))   # <class 'tuple'>
    print(args)

show(1, 2, 3)           # args = (1, 2, 3)
show("x", "y")          # args = ('x', 'y')
show()                  # args = ()
```

The name `args` is a convention — the `*` is what matters.

When you call a function with `func(*args)`, Python **unpacks** the tuple and passes each element as a separate positional argument:

```python
args = (8, 20)
divide(*args)           # same as divide(8, 20)
```

---

## 6. `**kwargs` — Variable Keyword Arguments

`**kwargs` collects all **keyword arguments** (name=value pairs) that are not explicitly named into a **dict**.

```python
def show(**kwargs):
    print(type(kwargs))  # <class 'dict'>
    print(kwargs)

show(vendor="ABC", amount=1000)   # kwargs = {'vendor': 'ABC', 'amount': 1000}
show()                            # kwargs = {}
```

When you call with `func(**kwargs)`, Python unpacks the dict and passes each key-value pair as a keyword argument.

---

## 7. `*args` vs `**kwargs` at a Glance

The table below describes each term. Knowing when to use which prevents the common mistake of treating them as interchangeable.

| | `*args` | `**kwargs` |
|---|---------|-----------|
| Collects | Positional arguments | Keyword (named) arguments |
| Type inside function | `tuple` | `dict` |
| Call-site syntax | `func(1, 2, 3)` | `func(a=1, b=2)` |
| Unpacking when calling | `func(*my_tuple)` | `func(**my_dict)` |
| Use when | Number of positional args is unknown | Caller may pass optional named parameters |

> `wrap(*args, **kwargs)` together is the universal wrapper signature — it forwards any combination of positional and keyword arguments to the original function unchanged.

---

## 8. `wrap(*args, **kwargs)` — the Universal Wrapper

A decorator's inner function should accept the same arguments as the function it wraps. Using `*args, **kwargs` together makes the decorator work for **any** function regardless of its signature.

```python
def log_deco(func):
    def wrap(*args, **kwargs):        # accepts anything
        print("values ", args)
        result = func(*args, **kwargs)   # forwards everything
        print("Result ", result)
        return result
    return wrap

@log_deco
def divide(a, b):
    return a / b

@log_deco
def add(*args):                       # same decorator, different signature
    return sum(args)
```

`log_deco` works on both `divide` (two fixed args) and `add` (variable args) without any change.

---

## 9. Decorator That Modifies Arguments — `greater_first`

A decorator is not limited to logging. It can modify the arguments before passing them on.

```python
def greater_first(func):
    def wrap(a, b):
        if a < b:
            a, b = b, a      # swap so a is always the larger value
        return func(a, b)
    return wrap

@log_deco
@greater_first
def divide(a, b):
    return a / b
```

`@log_deco` is listed first (outermost). `@greater_first` is listed second (innermost). Python applies them bottom-up at definition time, so `divide` becomes `log_deco(greater_first(divide))`.

Call sequence when `divide(8, 20)` is called:

```
log_deco's wrap(8, 20)
  → prints "values  (8, 20)"
  → calls greater_first's wrap(8, 20)
       → 8 < 20, swaps to (20, 8)
       → calls original divide(20, 8) = 2.5
  → prints "Result  2.5"
  → returns 2.5
```

Output:
```
values  (8, 20)
Result  2.5
2.5
```

---

## 10. `functools.wraps` — Preserving Function Metadata

Wrapping a function loses its name and docstring — `divide.__name__` becomes `"wrap"` instead of `"divide"`. `functools.wraps` fixes this.

```python
import functools

def log_deco(func):
    @functools.wraps(func)   # copies __name__, __doc__ from func onto wrap
    def wrap(*args, **kwargs):
        result = func(*args, **kwargs)
        return result
    return wrap
```

> This matters in production: logging systems, debuggers, and agent frameworks all read `__name__` and `__doc__` to identify functions. Without `functools.wraps`, every decorated function would appear as `"wrap"` in stack traces.

---

## 11. How `@tool` in LangChain Works — the Connection to Decorators

When you write agent code with LangChain, you use `@tool` to expose a Python function as a tool the LLM can call:

```python
from langchain_core.tools import tool

@tool
def classify_invoice(doc_number: str, amount: float) -> str:
    """Classify an SAP invoice as HIGH_VALUE or STANDARD based on amount."""
    return "HIGH_VALUE" if amount > 100_000 else "STANDARD"
```

`@tool` is a Python decorator — the same mechanism as `log_deco`. Internally it:

1. Takes your function as `func`
2. Reads `func.__name__` → tool name: `"classify_invoice"`
3. Reads `func.__doc__` → tool description shown to the LLM
4. Reads the type annotations (`doc_number: str`, `amount: float`) → builds the JSON schema the LLM uses to call the tool
5. Returns a `StructuredTool` object that wraps your function

The difference from a hand-written decorator is what the wrapper does: instead of logging or swapping arguments, `@tool` builds an object the LLM can discover and invoke.

| | `log_deco` | `@tool` (LangChain) |
|---|-----------|---------------------|
| Takes a function | ✓ | ✓ |
| Returns a wrapper | ✓ (returns `wrap`) | ✓ (returns `StructuredTool`) |
| Adds behaviour | Logging before/after | Exposes function to LLM as a callable tool |
| Uses `__name__` | No | Yes — becomes the tool name |
| Uses `__doc__` | No | Yes — LLM sees this as the tool description |
| Uses type hints | No | Yes — builds JSON schema from them |

> This is why `functools.wraps` matters in agent code: if the original `__name__` and `__doc__` are lost, `@tool` cannot build the right name and description. Always use `functools.wraps` when writing decorators that will wrap agent tools.

---

## 12. SAP FI Decorators — Logging and Validation

In ABC Ltd's pipeline, two decorators handle cross-cutting concerns on every document posting function.

```python
import functools

def log_posting(func):
    """Logs arguments and result for every posting call."""
    @functools.wraps(func)
    def wrap(*args, **kwargs):
        print(f"[LOG] Calling {func.__name__} with args={args} kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__} returned: {result}")
        return result
    return wrap

def validate_amount(func):
    """Rejects negative amounts before the function runs."""
    @functools.wraps(func)
    def wrap(doc_number, amount, *args, **kwargs):
        if amount < 0:
            raise ValueError(f"Negative amount rejected: {amount}")
        return func(doc_number, amount, *args, **kwargs)
    return wrap

@log_posting
@validate_amount
def post_invoice(doc_number, amount):
    return f"InvoiceDocument {doc_number} posted: EUR {amount:,.2f}"
```

Both decorators are applied every time `post_invoice` is called. Neither decorator knows or cares about the business logic inside the function — they handle logging and validation independently of each other.

---

## 13. Summary

| Concept | Key Point |
|---------|-----------|
| Decorator | A function that takes a function and returns a function |
| `@syntax` | Shorthand for `func = decorator(func)` — applied at import time |
| `*args` | Collects positional args into a tuple; unpacked with `func(*args)` |
| `**kwargs` | Collects keyword args into a dict; unpacked with `func(**kwargs)` |
| `wrap(*args, **kwargs)` | Universal wrapper — works for any function signature |
| Stacking decorators | Applied bottom-up at definition; executed top-down at call time |
| `functools.wraps` | Copies `__name__` and `__doc__` from the original function onto `wrap` |
| `@tool` (LangChain) | Same decorator mechanism; uses `__name__` and `__doc__` to build LLM tool schema |
