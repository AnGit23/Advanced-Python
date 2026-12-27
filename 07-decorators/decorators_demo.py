# ─────────────────────────────────────────────────────────────
# Chapter 07 — Decorators, *args, and **kwargs
# Source: https://www.youtube.com/watch?v=vAFl6tvrxOo&list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek&index=39
# Run:  python decorators_demo.py
# ─────────────────────────────────────────────────────────────

import functools

# ─────────────────────────────────────────────────────────────
# Demo 1 — The tutorial example: log_deco + greater_first
# ─────────────────────────────────────────────────────────────
print("=" * 55)
print("Demo 1 — log_deco + greater_first (tutorial example)")
print("=" * 55)

def log_deco(func):
    def wrap(*args):
        print("values ", args)
        result = func(*args)
        print("Result ", result)
        return result
    return wrap

def greater_first(func):
    def wrap(a, b):
        if a < b:
            a, b = b, a   # swap so a >= b before calling func
        return func(a, b)
    return wrap

@log_deco
@greater_first            # applied bottom-up: divide = log_deco(greater_first(divide))
def divide(a, b):
    return a / b

@log_deco
def add(*args):
    return sum(args)

print(divide(8, 20))    # 8 < 20 → swapped to (20, 8) → 20/8 = 2.5
print(divide(2, 4))     # 2 < 4  → swapped to (4, 2)  → 4/2 = 2
print(add(5, 7, 6))     # sum of three args = 18


# ─────────────────────────────────────────────────────────────
# Demo 2 — What @decorator is shorthand for
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 2 — @syntax is shorthand for manual assignment")
print("=" * 55)

def multiply(a, b):
    return a * b

multiply = log_deco(multiply)   # exactly what @log_deco does

print(multiply(3, 4))


# ─────────────────────────────────────────────────────────────
# Demo 3 — *args collects positional args into a tuple
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 3 — *args: variable positional arguments")
print("=" * 55)

def show_args(*args):
    print(f"type: {type(args)}")   # always a tuple
    print(f"args: {args}")
    print(f"len:  {len(args)}")

show_args(1, 2, 3)
print()
show_args("invoice", 142500, "1000")
print()
show_args()   # empty tuple — no error


# ─────────────────────────────────────────────────────────────
# Demo 4 — **kwargs collects keyword args into a dict
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 4 — **kwargs: variable keyword arguments")
print("=" * 55)

def show_kwargs(**kwargs):
    print(f"type:   {type(kwargs)}")   # always a dict
    print(f"kwargs: {kwargs}")

show_kwargs(vendor="ABC Ltd", amount=142500, doc_type="RE")
print()
show_kwargs()   # empty dict — no error


# ─────────────────────────────────────────────────────────────
# Demo 5 — *args and **kwargs together
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 5 — *args and **kwargs together")
print("=" * 55)

def show_all(*args, **kwargs):
    print(f"positional: {args}")
    print(f"keyword:    {kwargs}")

show_all(1, 2, company="1000", currency="EUR")

print()
# unpacking at the call site
my_args   = (8, 20)
my_kwargs = {"label": "Q4 invoice"}

def labelled_divide(a, b, label=""):
    return f"{label}: {a / b:.2f}"

print(labelled_divide(*my_args, **my_kwargs))   # unpacks both


# ─────────────────────────────────────────────────────────────
# Demo 6 — functools.wraps preserves __name__ and __doc__
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 6 — functools.wraps: preserve metadata")
print("=" * 55)

def log_without_wraps(func):
    def wrap(*args, **kwargs):
        return func(*args, **kwargs)
    return wrap

def log_with_wraps(func):
    @functools.wraps(func)   # copies __name__ and __doc__ onto wrap
    def wrap(*args, **kwargs):
        return func(*args, **kwargs)
    return wrap

def post_invoice(doc_number, amount):
    """Posts a vendor invoice to ACDOCA."""
    return f"{doc_number}: EUR {amount:,.2f}"

decorated_no_wraps = log_without_wraps(post_invoice)
decorated_wraps    = log_with_wraps(post_invoice)

print(f"without @functools.wraps: __name__ = '{decorated_no_wraps.__name__}'")
print(f"with    @functools.wraps: __name__ = '{decorated_wraps.__name__}'")
print(f"with    @functools.wraps: __doc__  = '{decorated_wraps.__doc__}'")


# ─────────────────────────────────────────────────────────────
# Demo 7 — SAP FI: @log_posting and @validate_amount
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 7 — SAP FI: stacked decorators on a posting function")
print("=" * 55)

def log_posting(func):
    @functools.wraps(func)
    def wrap(*args, **kwargs):
        print(f"[LOG] {func.__name__}  args={args}  kwargs={kwargs}")
        result = func(*args, **kwargs)
        print(f"[LOG] result: {result}")
        return result
    return wrap

def validate_amount(func):
    @functools.wraps(func)
    def wrap(doc_number, amount, *args, **kwargs):
        if amount < 0:
            raise ValueError(f"Negative amount rejected for {doc_number}: {amount}")
        return func(doc_number, amount, *args, **kwargs)
    return wrap

@log_posting
@validate_amount
def post_fi_invoice(doc_number, amount):
    """Posts a vendor invoice after validation and logging."""
    return f"InvoiceDocument {doc_number} posted: EUR {amount:,.2f}"

post_fi_invoice("5100001234", 142_500.00)
print()
post_fi_invoice("5100001235", 8_200.00)

print()
print("Attempting negative amount:")
try:
    post_fi_invoice("5100001236", -500.00)
except ValueError as e:
    print(f"ValueError: {e}")


# ─────────────────────────────────────────────────────────────
# Demo 8 — @tool pattern: how LangChain uses the same mechanism
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 8 — @tool pattern (simplified simulation)")
print("=" * 55)

def tool(func):
    """Simplified version of LangChain's @tool — reads name and docstring."""
    @functools.wraps(func)
    def wrap(*args, **kwargs):
        return func(*args, **kwargs)
    wrap.tool_name   = func.__name__
    wrap.description = func.__doc__ or "(no docstring)"
    wrap.is_tool     = True
    return wrap

@tool
def classify_invoice(doc_number: str, amount: float) -> str:
    """Classify an SAP invoice as HIGH_VALUE or STANDARD based on amount."""
    return "HIGH_VALUE" if amount > 100_000 else "STANDARD"

print(f"tool_name:   {classify_invoice.tool_name}")
print(f"description: {classify_invoice.description}")
print(f"is_tool:     {classify_invoice.is_tool}")
print(f"call result: {classify_invoice('5100001234', 142500.0)}")
