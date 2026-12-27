# Chapter 03 — Data Types: List, Tuple, Set, Dictionary

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)

## What This Chapter Covers

- Python's four built-in data structures and the one-line rule for choosing each
- **list** — ordered, mutable, duplicate-friendly; core operations: append, extend, sort, slice, count
- **tuple** — ordered, immutable; why immutability matters, unpacking, use as dictionary keys
- **set** — unordered, unique items; deduplication, O(1) membership, union / intersection / difference
- **dict** — key-value mapping; get with defaults, update, setdefault, dict comprehensions, nested access
- Operations comparison table: what each type can and cannot do
- Decision framework: how to pick the right type for the job
- AI pipeline data flow: which type carries data at each stage and why

## Why This Chapter Matters

Every piece of data in an AI pipeline is stored in one of these four types. An invoice arrives as a `dict`. A batch of invoices is a `list[dict]`. A set of already-processed IDs enables O(1) dedup checks. A cache key for LLM results is a `tuple` because only immutable objects are hashable. Choosing the wrong type — a list where a set is needed, a list where a dict is needed — produces slow or bug-prone code.

This chapter also completes a gap from [Chapter 02 — Exceptions](../02-exceptions/theory.md): the batch result list (`list[dict]`), set-based deduplication, and dict-based structured exception metadata are all patterns introduced there. This chapter explains the data structures beneath them.

## Contents

| File | What it covers |
|------|----------------|
| [theory.md](./theory.md) | Full theory: all four types with operations, comparison table, decision guide, SAP FI patterns |
| [data_types_demo.py](./data_types_demo.py) | Runnable code: 5 demos covering all types with SAP FI invoice-classifier scenarios |
| [data_types_visualizer.html](./data_types_visualizer.html) | Interactive: type chooser, operations explorer, set algebra visualiser, AI pipeline flow |

## Key Concepts Introduced

| Term | One-line Definition |
|------|---------------------|
| `list` | Ordered, mutable sequence — the default for collections that change |
| `tuple` | Ordered, immutable sequence — fixed records; can be used as dict keys |
| `set` | Unordered collection of unique items — dedup, O(1) membership, set algebra |
| `dict` | Key-value mapping — structured records, JSON-like, O(1) key lookup |
| Mutable | Can be changed after creation (list, set, dict) |
| Immutable | Cannot be changed after creation (tuple, str, int) |
| Hashable | Can be used as a dict key — requires immutability (tuple is; list is not) |
| O(1) lookup | Constant-time membership check regardless of collection size (set, dict) |
| O(n) lookup | Scan every element — slows down as collection grows (list, tuple) |
| Set algebra | Union, intersection, difference, symmetric difference between two sets |
| Dict comprehension | `{k: v for k, v in items}` — build a dict from a rule |
| List comprehension | `[f(x) for x in iterable]` — build a list from a rule |

## The Scenario

ABC Ltd's AI invoice classifier receives invoices as dicts from SAP S/4HANA, deduplicates using a set of processed IDs, batches them in a list, caches expensive LLM calls with a tuple key, parses the JSON response back into a dict, and collects the enriched results in a list of dicts. All four types appear in a single pipeline run.

## Open Questions

> **Doubt:** When two threads both write to a shared `list` or `dict`, are those operations thread-safe in Python? The answer depends on the GIL and the specific operation — simple `append` is effectively atomic due to the GIL, but `+=` on a list or compound update patterns are not. See [Chapter 01 — Multithreading](../01-multithreading/theory.md) for the GIL discussion.

## Prerequisites

- Python basics: variables, loops, functions
- [Chapter 02 — Exceptions](../02-exceptions/README.md) — batch result lists and dict-based exception metadata used there are explained here

## Next Chapter

[Chapter 04 — OOP: Classes and Objects](../04-oop/README.md) — compact syntax for building and transforming these collections, plus lazy evaluation for large datasets.
