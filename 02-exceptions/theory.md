# Chapter 02 — Exceptions in Python

> **Source:** [Python Tutorial 2026 — Telusko](https://www.youtube.com/playlist?list=PLsyeobzWxl7omDoEYrrf3oXvXxa6MPgek)
> **Purpose:** Builds the mental model for handling failures in Python — what exceptions are, how Python's exception hierarchy works, and how to write exception-handling code that is correct, readable, and appropriate for AI pipelines.
> **Cross-reference:** Exception handling is used in every chapter that follows. Chapter 01 — [Multithreading](../01-multithreading/theory.md) shows a specific pattern where unhandled exceptions in threads are silent — this chapter explains how to prevent that.

---

## 1. What Is an Exception?

Python programs follow a **normal flow**: statements execute top-to-bottom. An exception is an event that **interrupts** that flow because something unexpected happened — a file was not found, a network call timed out, the LLM returned malformed JSON.

Without any exception handling, Python stops the program immediately and prints a **traceback**:

```python
# This line raises a ZeroDivisionError and the program stops
result = 10 / 0
print("This line never runs")
```

```
ZeroDivisionError: division by zero
```

The goal of exception handling is not to suppress errors — it is to **decide consciously** what to do when things go wrong: retry, log and skip, clean up resources, or tell the user clearly what happened.

**SAP FI context:** In ABC Ltd's AI invoice classifier, the LLM API call will occasionally fail — rate limit exceeded, network timeout, model unavailable. If those failures are not handled, one bad invoice stops the entire month-end batch. Exception handling determines whether the system is production-ready.

**Layperson analogy:** You send a cheque to a supplier. It bounces (exception). You can: retry with a new cheque (retry), call the bank to understand why (log and investigate), or notify the accounts team (raise to a higher level). What you must not do is pretend the bounce never happened (swallow the exception silently).

---

## 2. The Exception Hierarchy

Python organises all exceptions into a class hierarchy. Understanding this tree determines what you catch and how broadly.

```
BaseException
│
├── SystemExit               ← raised by sys.exit(); should rarely be caught
├── KeyboardInterrupt        ← Ctrl+C; should rarely be caught
├── GeneratorExit            ← raised when generator/coroutine is closed
│
└── Exception                ← the root of all "regular" exceptions
    │
    ├── ArithmeticError
    │   ├── ZeroDivisionError
    │   └── OverflowError
    │
    ├── LookupError
    │   ├── KeyError         ← dict key not found
    │   └── IndexError       ← list index out of range
    │
    ├── ValueError           ← right type, wrong value: int("abc")
    ├── TypeError            ← wrong type: len(42)
    ├── AttributeError       ← object has no such attribute
    ├── FileNotFoundError    ← file or path does not exist
    ├── ConnectionError      ← network connection failed
    ├── TimeoutError         ← operation timed out
    ├── RuntimeError         ← general run-time error
    ├── StopIteration        ← iterator exhausted
    └── ImportError          ← module not found
```

The table shows the most important practical rule: **always catch the most specific exception you can name**. Catching `Exception` catches everything — including bugs in your own code that you did not expect. Catching `ConnectionError` catches exactly what you intended.

**SAP FI context:** An RFC connection failure to the ACDOCA gateway raises `ConnectionError` or a subclass. A malformed JSON response from the LLM raises `json.JSONDecodeError` (a subclass of `ValueError`). Knowing which layer raises which exception type lets you handle each one at the right level of the code.

---

## 3. try/except — The Basic Pattern

```python
try:
    # Code that might fail
    result = call_llm_api(invoice_text)
except SomeException:
    # Code that runs if SomeException is raised inside try
    result = None
```

Python enters the `try` block. If a line raises the specified exception, Python immediately jumps to the matching `except` block. Lines after the error in `try` are skipped. If no exception is raised, the `except` block is skipped entirely.

```python
def classify_invoice(invoice_text):
    try:
        response = llm_client.chat(invoice_text)   # could raise TimeoutError
        return response["category"]
    except TimeoutError:
        print("LLM API timed out — marking invoice as unclassified")
        return "UNCLASSIFIED"
```

**What the except block should do:**
- Handle the error (retry, return default, log)
- Never be empty — an empty `except` block silently swallows failures

---

## 4. Accessing the Exception Object

Add `as e` to inspect what went wrong:

```python
try:
    response = llm_client.chat(invoice_text)
except TimeoutError as e:
    # e contains the exception instance — message, type, stack trace
    print(f"Timeout for invoice {invoice_id}: {e}")
    return "UNCLASSIFIED"
```

The `str(e)` gives the error message. `type(e).__name__` gives the exception class name. This is essential for logging — you want to record what actually failed, not just that something failed.

---

## 5. Catching Multiple Exception Types

Use a tuple to catch several specific exceptions with the same handler:

```python
try:
    response = llm_client.chat(invoice_text)
except (TimeoutError, ConnectionError) as e:
    log.error(f"Network failure classifying invoice {invoice_id}: {e}")
    return "UNCLASSIFIED"
```

Or use separate `except` blocks when each type needs different handling:

```python
try:
    response = llm_client.chat(invoice_text)
    category = json.loads(response.text)["category"]
except TimeoutError:
    # Network was slow — worth retrying
    return retry_classify(invoice_text)
except json.JSONDecodeError as e:
    # LLM returned something that is not valid JSON — log for review
    log.warning(f"LLM returned malformed JSON: {e}")
    return "MANUAL_REVIEW"
except KeyError:
    # JSON parsed but 'category' key was missing — prompt engineering issue
    log.warning(f"LLM response missing 'category' key: {response.text}")
    return "MANUAL_REVIEW"
```

Python checks `except` blocks from top to bottom and executes the **first** one that matches. Order matters: put specific exceptions before broad ones.

```python
# Wrong order — ValueError is a subclass of Exception,
# so the broad except catches it first and the specific block never runs
try:
    value = int(user_input)
except Exception:    # too broad — catches everything including the ValueError below
    pass
except ValueError:   # unreachable
    pass

# Correct order — specific first
try:
    value = int(user_input)
except ValueError:   # catches "abc" or "" passed to int()
    value = 0
except Exception as e:
    log.error(f"Unexpected error parsing input: {e}")
    raise
```

---

## 6. else — The Happy Path Block

The `else` block runs **only when no exception was raised** inside `try`. This is cleaner than putting the happy-path code inside `try`, because code inside `try` could itself raise an exception that you would catch accidentally.

```python
try:
    response = llm_client.chat(invoice_text)
except (TimeoutError, ConnectionError) as e:
    log.error(f"API failure: {e}")
    return "UNCLASSIFIED"
else:
    # Only runs if the API call succeeded — no accidental catching of bugs here
    category = response["category"]
    db.save_classification(invoice_id, category)
    return category
```

**SAP FI context:** At ABC Ltd, the ACDOCA query and the subsequent GL-posting step are logically separate. If the query succeeds, the posting step happens. If the query fails, the posting step must not happen and must not accidentally be caught by the query's `except` block. `else` enforces this cleanly.

---

## 7. finally — Guaranteed Cleanup

`finally` runs **always** — whether the `try` block succeeded, raised an exception, hit a `return`, or even hit a `break` or `continue`. It is the right place for cleanup: closing files, releasing locks, logging duration.

```python
import time

def classify_invoice(invoice_id, invoice_text):
    start = time.time()
    try:
        response = llm_client.chat(invoice_text)
        return response["category"]
    except (TimeoutError, ConnectionError) as e:
        log.error(f"API failure for {invoice_id}: {e}")
        return "UNCLASSIFIED"
    finally:
        # Runs regardless of whether the API call succeeded or failed
        duration_ms = (time.time() - start) * 1000
        log.info(f"Invoice {invoice_id} classification took {duration_ms:.0f}ms")
```

```
try block runs
    ↓ (success path)         ↓ (exception path)
else block runs            except block runs
    ↓                           ↓
finally always runs ←──────────┘
```

**Common use case — closing a resource:**

```python
rfc_connection = open_rfc_connection()
try:
    result = rfc_connection.query("SELECT * FROM ACDOCA WHERE RBUKRS = '1000'")
except Exception as e:
    log.error(f"ACDOCA query failed: {e}")
    raise
finally:
    rfc_connection.close()   # always closes, even if query raised
```

---

## 8. Raising Exceptions

Use `raise` to signal that something is wrong. This is how you communicate failures up the call stack.

```python
def parse_invoice_amount(raw_amount: str) -> float:
    # raw_amount comes from an OCR scan — might be garbage
    try:
        return float(raw_amount.replace(",", "").replace("€", "").strip())
    except ValueError:
        raise ValueError(
            f"Cannot parse invoice amount: '{raw_amount}'. "
            f"Expected a number like '1,234.56' or '€ 500'"
        )
```

`raise` with no argument **re-raises** the current exception — useful inside `except` blocks when you want to log the error and then let it propagate:

```python
try:
    response = llm_client.chat(invoice_text)
except Exception as e:
    log.error(f"Unexpected error: {e}")
    raise            # re-raises the same exception — caller decides what to do
```

---

## 9. Custom Exceptions

For production AI systems, define your own exception classes. They make error handling in calling code precise and readable.

```python
# exceptions.py — module for ABC Ltd AI backend

class InvoiceClassificationError(Exception):
    """Raised when an invoice cannot be classified by the LLM."""
    pass


class ACDOCAConnectionError(Exception):
    """Raised when the RFC connection to the ACDOCA gateway fails."""
    pass


class RateLimitExceeded(Exception):
    """Raised when the LLM API returns a 429 rate-limit response."""
    def __init__(self, retry_after_seconds: int):
        super().__init__(f"Rate limit hit — retry after {retry_after_seconds}s")
        self.retry_after = retry_after_seconds
```

Custom exceptions can carry data:

```python
def classify_invoice(invoice_id, text):
    response = llm_client.chat(text)
    if response.status_code == 429:
        retry_after = int(response.headers.get("Retry-After", 60))
        raise RateLimitExceeded(retry_after)      # caller can read .retry_after
```

Calling code:

```python
try:
    category = classify_invoice(invoice_id, text)
except RateLimitExceeded as e:
    log.warning(f"Rate limited — sleeping {e.retry_after}s before retry")
    time.sleep(e.retry_after)
    category = classify_invoice(invoice_id, text)
```

---

## 10. Exception Chaining

When you catch one exception and raise a different one, use `raise NewError(...) from original_error`. This preserves the full chain of what went wrong.

```python
def get_acdoca_balance(company_code: str) -> float:
    try:
        raw = rfc_client.call("ACDOCA_QUERY", RBUKRS=company_code)
        return float(raw["BALANCE"])
    except ConnectionError as e:
        # Wrap the low-level error in a domain-specific error
        raise ACDOCAConnectionError(
            f"Cannot fetch ACDOCA balance for company code {company_code}"
        ) from e   # 'from e' attaches the original ConnectionError as the cause
```

The traceback then shows:
```
ConnectionError: [Errno 111] Connection refused
The above exception was the direct cause of the following exception:
ACDOCAConnectionError: Cannot fetch ACDOCA balance for company code 1000
```

This is far more useful than just `ACDOCAConnectionError` alone — the original cause is visible.

---

## 11. AI-Specific Exception Patterns

### 11a. LLM API Errors

LLM provider SDKs (OpenAI, Anthropic) raise their own exception classes. These are subclasses of `Exception`, so the standard patterns apply:

```python
# Using openai Python SDK
import openai

def classify_invoice(invoice_text: str) -> str:
    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": invoice_text}],
            timeout=10.0
        )
        return response.choices[0].message.content
    except openai.RateLimitError as e:
        # HTTP 429 — too many requests; extract wait time from headers
        raise RateLimitExceeded(retry_after_seconds=60) from e
    except openai.APITimeoutError as e:
        # Network timed out waiting for the LLM response
        raise InvoiceClassificationError(f"LLM timeout: {e}") from e
    except openai.BadRequestError as e:
        # Invoice text too long, or prompt was refused
        raise InvoiceClassificationError(f"Bad request to LLM: {e}") from e
    except openai.APIConnectionError as e:
        # Could not reach the API endpoint at all
        raise InvoiceClassificationError(f"Cannot reach LLM API: {e}") from e
```

### 11b. JSON Parse Failures

LLMs are instructed to return structured JSON but sometimes return plain text, markdown, or partial JSON. Never call `json.loads()` without handling `JSONDecodeError`:

```python
import json

def parse_llm_json(raw_text: str) -> dict:
    # Strip markdown code fences the LLM sometimes adds
    cleaned = raw_text.strip().removeprefix("```json").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise InvoiceClassificationError(
            f"LLM returned non-JSON output: {repr(raw_text[:200])}"
        ) from e
```

---

## 12. Retry with Exponential Backoff

Rate limits and transient network errors are **expected** in production AI pipelines. The correct response is a retry with exponential backoff — wait longer on each failure to avoid hammering the API.

```python
import time
import random

def classify_with_retry(invoice_id: str, text: str, max_attempts: int = 3) -> str:
    for attempt in range(1, max_attempts + 1):
        try:
            return classify_invoice(text)
        except RateLimitExceeded as e:
            if attempt == max_attempts:
                raise   # exhausted all retries — propagate up
            wait = e.retry_after + random.uniform(0, 2)   # jitter avoids thundering herd
            log.warning(f"[{invoice_id}] Rate limit hit (attempt {attempt}/{max_attempts}) — waiting {wait:.1f}s")
            time.sleep(wait)
        except InvoiceClassificationError:
            if attempt == max_attempts:
                raise
            wait = 2 ** attempt        # 2s, 4s, 8s — exponential backoff
            log.warning(f"[{invoice_id}] Classification failed (attempt {attempt}/{max_attempts}) — waiting {wait}s")
            time.sleep(wait)
```

**Key pattern:** retry only on recoverable errors (`RateLimitExceeded`, `TimeoutError`). Never retry on `BadRequestError` — the prompt is wrong and retrying will just fail again.

---

## 13. Partial Failures in Batch Processing

When processing a batch of invoices, one failure must not stop the rest. The correct pattern:

```python
def classify_batch(invoices: list[dict]) -> list[dict]:
    results = []
    for inv in invoices:
        try:
            category = classify_with_retry(inv["id"], inv["text"])
            results.append({"id": inv["id"], "category": category, "status": "ok"})
        except Exception as e:
            # Log the failure but continue to the next invoice
            log.error(f"Invoice {inv['id']} failed permanently: {e}")
            results.append({"id": inv["id"], "category": "MANUAL_REVIEW", "status": "error", "error": str(e)})
    return results
```

The result list captures both successes and failures. After the batch, you can query `[r for r in results if r["status"] == "error"]` to see what needs manual attention.

**SAP FI context:** At ABC Ltd month-end close, 400 vendor invoices arrive for classification. If invoice 237 hits a token-limit error (the PDF is very long), the system marks it for manual review and continues with invoices 238–400. The finance team sees one item in the manual review queue instead of a crashed process.

---

## 14. Never Swallow Exceptions Silently

The worst exception pattern is an empty `except` block:

```python
# WRONG — this hides all failures silently
try:
    result = classify_invoice(text)
except:
    pass     # you will never know why this failed

# WRONG — slightly better but still swallows the error
try:
    result = classify_invoice(text)
except Exception:
    result = None   # caller gets None with no indication of what went wrong
```

Minimum acceptable pattern — always log:

```python
try:
    result = classify_invoice(text)
except Exception as e:
    log.error(f"Classification failed for invoice {invoice_id}: {type(e).__name__}: {e}")
    result = "MANUAL_REVIEW"
```

**Decision framework for each `except` block:**

| Situation | Action |
|-----------|--------|
| Recoverable, expected failure (rate limit, timeout) | Retry with backoff; log at WARNING |
| Partial failure in batch (one item in many) | Log at ERROR; continue to next item |
| Unrecoverable failure (bad prompt, wrong API key) | Log at ERROR; raise or return error sentinel |
| Unexpected failure (bug in your code) | Do not catch; let it propagate; fix the bug |
| Resource cleanup needed regardless of outcome | Use `finally` |

The table captures the five scenarios that cover the vast majority of real exception-handling decisions in AI backends.

---

## 15. Summary

```
try:
    <code that might fail>          ← run this
except SpecificError as e:
    <handle that specific error>    ← if SpecificError was raised
except (TypeA, TypeB) as e:
    <handle either type>            ← if TypeA or TypeB was raised
else:
    <happy-path code>               ← only if NO exception was raised
finally:
    <cleanup code>                  ← ALWAYS runs

raise SomeException("message")     ← signal a failure up the call stack
raise NewError("...") from e       ← wrap and preserve the original cause
```

**Rules to follow in AI pipelines:**

1. **Catch specific types** — `TimeoutError`, not `Exception`, unless you have a reason
2. **Never swallow silently** — always log at minimum
3. **Retry on transient errors** — rate limits and timeouts; not on bad requests
4. **Batch processing isolates failures** — one invoice's error must not kill the batch
5. **Custom exceptions carry context** — `RateLimitExceeded(retry_after=60)` is better than `Exception("rate limit")`
6. **finally for cleanup** — connections, file handles, timers always close

---

## References

- Python docs — [Built-in Exceptions hierarchy](https://docs.python.org/3/library/exceptions.html)
- Python docs — [The try statement](https://docs.python.org/3/reference/compound_stmts.html#the-try-statement)
- OpenAI Python SDK — error types in `openai` package
- Cross-reference: [Chapter 01 — Multithreading](../01-multithreading/theory.md) — exception handling in threads requires extra care; unhandled exceptions in a thread do not propagate to the main thread
