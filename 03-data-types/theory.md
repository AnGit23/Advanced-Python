# Chapter 03 — Data Types: List, Tuple, Set, Dictionary

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
> **Purpose:** Covers Python's four core built-in data structures — what they store, what makes each unique, and which operations matter most for AI and financial data pipelines.
> **Cross-reference:** These types appear in every chapter. Chapter 02 — [Exceptions](../02-exceptions/theory.md) uses `list` for batch processing results and `dict` for structured exception metadata. Chapter 01 — [Multithreading](../01-multithreading/theory.md) passes `list` and `dict` as shared state between threads.

---

## 1. Why Data Structures Matter in AI Code

An AI pipeline is a series of transformations: raw invoices arrive as text, get structured into dicts, get collected into lists, get deduplicated with sets, and get aggregated back into dicts for the response. Choosing the wrong structure at any step — a list where a set is needed, a list where a dict is needed — produces slow, bug-prone code.

The four types and their one-line rule:

| Type | Ordered? | Mutable? | Duplicates? | Use when |
|------|----------|----------|-------------|----------|
| `list` | Yes | Yes | Yes | Ordered collection that changes over time |
| `tuple` | Yes | No | Yes | Fixed record — should never change after creation |
| `set` | No | Yes | No | Deduplication, membership check, set algebra |
| `dict` | Yes (3.7+) | Yes | Keys: No | Key→value lookup; structured records |

The table is the decision framework. Each section below builds on it.

---

## 2. List

A `list` is an ordered, mutable sequence. Items can be any type. Duplicates are allowed. Use it for collections that grow, shrink, or get reordered.

### Creating a list

```python
# Empty list
invoices = []

# Literal
company_codes = ["1000", "2000", "3000", "4000"]

# From another iterable
unique_vendors = list({"SIEMENS", "BOSCH", "BASF"})

# List comprehension — build from a rule
amounts = [inv["amount"] for inv in invoice_records if inv["currency"] == "EUR"]
```

### Reading

```python
codes = ["1000", "2000", "3000", "4000"]

codes[0]        # "1000"   — first item
codes[-1]       # "4000"   — last item
codes[1:3]      # ["2000", "3000"] — slice (start inclusive, end exclusive)
codes[::2]      # ["1000", "3000"] — every other item
len(codes)      # 4
"2000" in codes # True
```

### Mutating

```python
results = []

results.append("AP_INVOICE")          # add to end
results.extend(["CREDIT_MEMO", "SR"]) # add multiple items
results.insert(0, "MANUAL_REVIEW")    # insert at index

results.remove("SR")                  # remove first occurrence by value
popped = results.pop()                # remove and return last item
popped = results.pop(0)               # remove and return item at index 0

results.sort()                        # sort in place (ascending)
results.sort(reverse=True)            # sort in place (descending)
results.reverse()                     # reverse in place
```

### Searching and aggregating

```python
amounts = [1200.0, 500.0, 8750.0, 500.0, 3200.0]

amounts.index(500.0)   # 1 — first position of value (raises ValueError if missing)
amounts.count(500.0)   # 2 — how many times value appears
min(amounts)           # 500.0
max(amounts)           # 8750.0
sum(amounts)           # 14150.0
sorted(amounts)        # returns a NEW sorted list; original unchanged
```

**SAP FI context:** At ABC Ltd, the classifier collects results as a list:
```python
batch_results = []
for inv in invoices:
    category = classify_invoice(inv["text"])
    batch_results.append({"id": inv["id"], "category": category})
# batch_results is ordered — same order as invoices arrived
```

---

## 3. Tuple

A `tuple` is an ordered, **immutable** sequence. Once created, it cannot be changed. This is not a limitation — it is a signal: "this data must not change."

### Creating a tuple

```python
# Parentheses (optional — the comma is what makes a tuple)
posting_key = ("1000", "2024", "001")   # (company_code, fiscal_year, period)

# Single-element tuple — trailing comma is mandatory
single = ("1000",)   # without comma: ("1000") is just a string in parentheses

# From another iterable
codes_tuple = tuple(["1000", "2000", "3000"])

# Unpacking
company, year, period = posting_key   # assigns each element to a variable
```

### Reading (same as list, no mutation)

```python
posting_key = ("1000", "2024", "001")

posting_key[0]           # "1000"
posting_key[-1]          # "001"
len(posting_key)         # 3
"1000" in posting_key    # True
posting_key.count("1000") # 1
posting_key.index("2024") # 1
```

### Why immutability matters

```python
# Tuples can be used as dictionary keys — lists cannot
# (dict keys must be hashable; mutable objects are not hashable)
cache = {}
cache[("1000", "2024")] = 1_234_567.89   # valid
cache[["1000", "2024"]] = 1_234_567.89   # TypeError: unhashable type: 'list'
```

**When to use tuple over list:**

| Use `tuple` | Use `list` |
|-------------|-----------|
| Record that should not change: `(company_code, fiscal_year)` | Batch that grows: `results.append(...)` |
| Dictionary key | Dictionary value that gets updated |
| Return multiple values from a function | Collection being sorted or filtered |
| Coordinates, RGB colours, DB row | Queue of items to process |

**SAP FI context:** A GL posting key `("1000", "0001", "2024", "50")` — company code, document number, year, item — is a natural tuple. It identifies a single line item uniquely and must never be modified in place. Used as a cache key to avoid re-fetching the same ACDOCA row.

---

## 4. Set

A `set` is an unordered collection of **unique** items. Adding a duplicate has no effect. The defining use cases are: deduplication, membership testing (much faster than a list), and set algebra (union, intersection, difference).

### Creating a set

```python
# Literal — curly braces, but NOT empty (empty {} creates a dict)
categories = {"AP_INVOICE", "CREDIT_MEMO", "SERVICE_RECEIPT"}

# Empty set — must use set() constructor
seen = set()

# From another iterable — deduplication happens automatically
raw = ["AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE", "AP_INVOICE"]
unique_categories = set(raw)   # {"AP_INVOICE", "CREDIT_MEMO"}
```

### Mutating

```python
seen = {"AP_INVOICE", "CREDIT_MEMO"}

seen.add("SERVICE_RECEIPT")           # add one item (no effect if already present)
seen.update(["MANUAL_REVIEW", "AP_INVOICE"])  # add multiple; duplicates ignored

seen.remove("CREDIT_MEMO")            # remove — raises KeyError if missing
seen.discard("CREDIT_MEMO")           # remove — no error if missing (safer)
seen.pop()                            # remove and return an arbitrary item
seen.clear()                          # remove all items
```

### Set algebra — the unique power of sets

```python
classified   = {"INV-001", "INV-002", "INV-003", "INV-004"}
failed       = {"INV-003", "INV-005"}
all_invoices = {"INV-001", "INV-002", "INV-003", "INV-004", "INV-005"}

# Union — everything in either set
classified | failed              # {"INV-001", "INV-002", "INV-003", "INV-004", "INV-005"}

# Intersection — only what is in both sets
classified & failed              # {"INV-003"}  — classified but also failed?

# Difference — in first but not in second
all_invoices - classified        # {"INV-005"} — invoices not yet classified
classified - failed              # {"INV-001", "INV-002", "INV-004"} — clean results

# Symmetric difference — in one but not both
classified ^ all_invoices        # {"INV-005"} — invoices in exactly one set

# Subset / superset
failed.issubset(all_invoices)    # True — every failed invoice is in all_invoices
all_invoices.issuperset(classified) # True
```

### Membership — O(1) vs O(n)

```python
# List membership check: Python scans the whole list (O(n) — slow for large batches)
if invoice_id in large_list:   # checks each element one by one

# Set membership check: hash lookup (O(1) — instant regardless of size)
processed_ids = set()
if invoice_id not in processed_ids:
    process(invoice_id)
    processed_ids.add(invoice_id)
```

**SAP FI context:** ABC Ltd classifies invoices from multiple sources. Some arrive duplicated across feeds. A set of `processed_vendor_ids` prevents the same vendor's invoice from being classified twice in the same batch:
```python
processed = set()
for inv in incoming_feed:
    if inv["vendor_id"] in processed:
        continue          # already handled this vendor in this batch
    processed.add(inv["vendor_id"])
    classify(inv)
```

---

## 5. Dictionary

A `dict` maps keys to values. Keys must be unique and hashable (strings, numbers, tuples). Values can be anything. In Python 3.7+ dicts preserve insertion order. The most common structure in AI code — JSON responses, invoice records, and API payloads are all dicts.

### Creating a dict

```python
# Literal
invoice = {
    "id": "INV-2024-001",
    "vendor": "Siemens AG",
    "amount": 12500.0,
    "currency": "EUR",
    "category": None
}

# Empty dict
result = {}

# Dict comprehension — build from a rule
amount_by_id = {inv["id"]: inv["amount"] for inv in invoice_records}
# {"INV-001": 1200.0, "INV-002": 500.0, ...}

# From list of key-value pairs
config = dict([("model", "gpt-4o-mini"), ("temperature", 0.1)])
```

### Reading

```python
invoice["vendor"]                # "Siemens AG" — raises KeyError if key missing
invoice.get("category")          # None — returns None if key missing (no error)
invoice.get("category", "UNKNOWN") # "UNKNOWN" — custom default if key missing

"amount" in invoice              # True — check key existence
invoice.keys()                   # dict_keys(["id", "vendor", "amount", ...])
invoice.values()                 # dict_values(["INV-2024-001", "Siemens AG", ...])
invoice.items()                  # dict_items([("id", "INV-2024-001"), ...])

# Iterating
for key, value in invoice.items():
    print(f"{key}: {value}")
```

### Mutating

```python
invoice["category"] = "AP_INVOICE"     # add or update a key
invoice.update({"confidence": 0.94, "reviewed": False})  # add/update multiple

removed = invoice.pop("reviewed")      # remove key and return its value
invoice.pop("missing_key", None)       # remove — returns None if key absent (no error)

invoice.setdefault("retries", 0)       # set only if key does not already exist
invoice.setdefault("retries", 99)      # no effect — key already exists
```

### Nested dicts — the standard shape of LLM responses

```python
# OpenAI API response (simplified)
response = {
    "id": "chatcmpl-abc123",
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": '{"category": "AP_INVOICE", "confidence": 0.94}'
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {"prompt_tokens": 150, "completion_tokens": 30}
}

# Accessing nested values
content = response["choices"][0]["message"]["content"]
tokens_used = response["usage"]["prompt_tokens"]

# Safe access with .get() at each level
content = (response.get("choices") or [{}])[0].get("message", {}).get("content", "")
```

**SAP FI context:** An invoice record in ABC Ltd's pipeline is always a dict. It starts sparse and gets enriched as it moves through the pipeline:
```python
# Stage 1: arrives from ERP
invoice = {"id": "INV-001", "vendor_id": "V-123", "amount": 12500.0}

# Stage 2: LLM classification adds category
invoice["category"] = "AP_INVOICE"
invoice["confidence"] = 0.94

# Stage 3: ACDOCA check adds posting status
invoice["acdoca_status"] = "POSTED"
invoice["posting_date"] = "2024-12-01"
```

---

## 6. Operations Comparison

The table covers which operations each type supports — before choosing a type, verify it has the operations your code needs.

| Operation | list | tuple | set | dict |
|-----------|------|-------|-----|------|
| Indexing `x[0]` | ✅ | ✅ | ❌ | ✅ (by key) |
| Slicing `x[1:3]` | ✅ | ✅ | ❌ | ❌ |
| `len(x)` | ✅ | ✅ | ✅ | ✅ |
| `item in x` | ✅ O(n) | ✅ O(n) | ✅ O(1) | ✅ O(1) key check |
| `.append()` / `.add()` | ✅ | ❌ | ✅ | ❌ (use `d[k]=v`) |
| `.sort()` | ✅ | ❌ | ❌ | ❌ |
| Union / intersection | ❌ | ❌ | ✅ | ❌ |
| Key→value lookup | ❌ | ❌ | ❌ | ✅ |
| Usable as dict key | ❌ | ✅ | ❌ | ❌ |
| Preserves insertion order | ✅ | ✅ | ❌ | ✅ (3.7+) |
| Allows duplicates | ✅ | ✅ | ❌ | Keys: No |

---

## 7. Choosing the Right Type — Decision Guide

```
Is the data a key → value mapping?
  YES → dict

Is the data a collection of unique items, or do you need set algebra?
  YES → set

Is the data ordered and must never change after creation?
  YES → tuple

Is the data ordered and needs to grow, shrink, or be sorted?
  YES → list
```

**SAP FI patterns mapped to types:**

| Scenario | Type | Why |
|----------|------|-----|
| Batch of invoices to process | `list[dict]` | Ordered; each invoice is a key-value record |
| GL posting key `(company, year, period)` | `tuple` | Immutable identifier; usable as cache key |
| Unique vendor IDs already processed | `set` | O(1) membership check; deduplication |
| LLM API response | `dict` | JSON → Python dict naturally |
| Classification categories returned by LLM | `set` | Automatic deduplication; intersection with allowed categories |
| Configuration values for AI backend | `dict` | Key-value lookup; `config.get("timeout", 10)` |
| Sorted amounts for a period | `list` | Ordered; supports `sort()`, `sum()`, slicing |

---

## 8. Summary

```python
# list   — ordered, mutable, duplicates allowed
invoices = []
invoices.append({"id": "INV-001"})
invoices.sort(key=lambda x: x["id"])

# tuple  — ordered, immutable, duplicates allowed
posting_key = ("1000", "2024", "001")
company, year, period = posting_key   # unpack

# set    — unordered, unique items only
processed = set()
processed.add("INV-001")
remaining = all_ids - processed       # set difference

# dict   — key → value, ordered (3.7+)
invoice = {"id": "INV-001", "amount": 12500.0}
invoice["category"] = "AP_INVOICE"
category = invoice.get("category", "UNKNOWN")
```

---

## References

- Python docs — [list](https://docs.python.org/3/library/stdtypes.html#list)
- Python docs — [tuple](https://docs.python.org/3/library/stdtypes.html#tuple)
- Python docs — [set](https://docs.python.org/3/library/stdtypes.html#set)
- Python docs — [dict](https://docs.python.org/3/library/stdtypes.html#dict)
- Cross-reference: [Chapter 02 — Exceptions](../02-exceptions/theory.md) — `list` used for batch results; `dict` for structured exception metadata; `set` for deduplication
