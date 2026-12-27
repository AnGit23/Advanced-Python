"""
Chapter 02 — Exceptions in Python
Demonstrates: error types, try/except, multiple except blocks, finally,
              custom exceptions, exception chaining, retry with backoff,
              and batch processing with partial failure isolation.

Run the full file to see all demonstrations sequentially, or comment out
sections you don't need.
"""

import json
import time
import random


# ─────────────────────────────────────────────────────────────────
# SECTION 1: No exception handling — the program crashes
# This is the starting point. Without try/except, any error stops
# the entire program and prints a traceback.
# ─────────────────────────────────────────────────────────────────

def demo_no_handling():
    print("\n── DEMO 1: No exception handling ──")
    a = 5
    b = 0
    # ZeroDivisionError is raised here — Python prints traceback and stops
    # result = a / b   ← uncomment to see the crash
    print("(line is commented out — uncomment to observe the traceback)")
    print("End of execution would NOT be reached if the crash happened")

    print("End of execution")


# ─────────────────────────────────────────────────────────────────
# SECTION 2: Broad except Exception — catches everything
# Problem: message is hardcoded as "Division by zero" but the actual
# error might be ValueError. The wrong message confuses the user.
# This matches what the Telusko tutorial demonstrates as the naive approach.
# ─────────────────────────────────────────────────────────────────

def demo_broad_except():
    print("\n── DEMO 2: Broad except Exception — wrong message problem ──")
    a = 5
    b = 0
    try:
        result = a / b
        print("Result is:", result)
    except Exception:
        # Hardcoded message is wrong when a different error occurs
        print("An error occurred: Division by zero is not allowed.")

    print("End of execution")


def demo_broad_except_value_error():
    print("\n── DEMO 2b: Same broad handler catches ValueError with wrong message ──")
    # Simulate user entering 't' instead of a number
    raw_denominator = "t"
    try:
        a = 5
        b = int(raw_denominator)         # raises ValueError — 't' is not a number
        result = a / b
        print("Result is:", result)
    except Exception as e:
        # Still prints "Division by zero" but the actual error is ValueError
        print("An error occurred: Division by zero is not allowed.", e)
        # Output: "An error occurred: Division by zero is not allowed. invalid literal..."
        # The message is misleading — this is why specific types matter

    print("End of execution")


# ─────────────────────────────────────────────────────────────────
# SECTION 3: Specific except blocks — correct handling per error type
# Each exception type gets an appropriate message and action.
# Order: specific types first, broad Exception last as a safety net.
# ─────────────────────────────────────────────────────────────────

def demo_specific_except(raw_a: str = "4", raw_b: str = "t"):
    print(f"\n── DEMO 3: Specific except blocks — inputs: a='{raw_a}', b='{raw_b}' ──")
    try:
        a = int(raw_a)                   # raises ValueError if raw_a is not a number
        b = int(raw_b)                   # raises ValueError if raw_b is not a number
        result = a / b                   # raises ZeroDivisionError if b == 0
        print("Result is:", result)
    except ZeroDivisionError as zde:
        # Correct message for the correct error
        print("An error occurred: Division by zero is not allowed.", zde)
    except ValueError as ve:
        # Correct message for the correct error
        print("An error occurred: Invalid input. Please enter numeric values only.", ve)
    except Exception as e:
        # Safety net for anything else unexpected
        print("An unexpected error occurred:", e)

    print("End of execution")


# ─────────────────────────────────────────────────────────────────
# SECTION 4: finally — resource cleanup even when the app crashes
# DB connections and file handles must be closed regardless of outcome.
# finally guarantees this.
# ─────────────────────────────────────────────────────────────────

class FakeRFCConnection:
    """Simulates an RFC connection to a SAP S/4HANA system."""
    def __init__(self, system: str):
        self.system = system
        self.open = False

    def connect(self):
        self.open = True
        print(f"  [RFC] Connected to {self.system}")

    def query(self, table: str, company_code: str):
        if company_code == "9999":
            raise ConnectionError(f"Company code {company_code} not found in {table}")
        return {"balance": 1_234_567.89}

    def close(self):
        if self.open:
            print(f"  [RFC] Connection to {self.system} closed")
            self.open = False


def demo_finally():
    print("\n── DEMO 4: finally — always closes the connection ──")
    conn = FakeRFCConnection("S4H_PROD")
    conn.connect()

    try:
        # Try with company_code "9999" to trigger an error
        result = conn.query("ACDOCA", "9999")
        print("  Balance:", result["balance"])
    except ConnectionError as e:
        print(f"  Query failed: {e}")
    finally:
        # This runs whether the query succeeded or failed
        # Without finally, a crash would leak the open connection
        conn.close()

    print("  Program continues after the try/finally block")


def demo_finally_success():
    print("\n── DEMO 4b: finally runs on success path too ──")
    conn = FakeRFCConnection("S4H_PROD")
    conn.connect()

    try:
        result = conn.query("ACDOCA", "1000")   # valid company code — no error
        print("  Balance:", result["balance"])
    except ConnectionError as e:
        print(f"  Query failed: {e}")
    finally:
        conn.close()   # still runs — finally is unconditional

    print("  Program continues after the try/finally block")


# ─────────────────────────────────────────────────────────────────
# SECTION 5: else — happy-path code separated from error-handling code
# else runs only when no exception was raised in try.
# Keeps the success logic out of the try block.
# ─────────────────────────────────────────────────────────────────

def demo_else():
    print("\n── DEMO 5: else — separates success logic from try block ──")
    conn = FakeRFCConnection("S4H_PROD")
    conn.connect()

    try:
        result = conn.query("ACDOCA", "1000")
    except ConnectionError as e:
        print(f"  Query failed: {e}")
    else:
        # Only runs if try completed without raising
        # If we put this inside try, any bug here would be caught by except
        print(f"  Query succeeded. Processing balance: {result['balance']}")
        # ... post-query processing goes here safely
    finally:
        conn.close()


# ─────────────────────────────────────────────────────────────────
# SECTION 6: Custom exceptions — carry domain-specific context
# Subclass Exception to create named, structured error types.
# Callers can catch them precisely and read structured data from them.
# ─────────────────────────────────────────────────────────────────

class InvoiceClassificationError(Exception):
    """Raised when an invoice cannot be classified by the LLM."""
    pass


class RateLimitExceeded(Exception):
    """Raised when the LLM API returns a 429 rate-limit response."""
    def __init__(self, retry_after_seconds: int):
        super().__init__(f"Rate limit hit — retry after {retry_after_seconds}s")
        # Store structured data the caller can read
        self.retry_after = retry_after_seconds


class ACDOCAConnectionError(Exception):
    """Raised when the RFC connection to ACDOCA fails."""
    pass


def simulate_llm_classify(invoice_text: str, scenario: str) -> dict:
    """Simulates an LLM API call with controllable failure modes."""
    if scenario == "rate_limit":
        raise RateLimitExceeded(retry_after_seconds=30)
    if scenario == "timeout":
        raise InvoiceClassificationError("LLM API timed out after 10s")
    if scenario == "malformed_json":
        # LLM returned markdown instead of JSON
        raise InvoiceClassificationError(
            "LLM returned non-JSON output: '```json\\n{category: ...'"
        )
    return {"category": "AP_INVOICE", "confidence": 0.94}


def demo_custom_exceptions():
    print("\n── DEMO 6: Custom exceptions with structured data ──")
    for scenario in ["success", "rate_limit", "timeout", "malformed_json"]:
        print(f"\n  Scenario: {scenario}")
        try:
            result = simulate_llm_classify("Invoice from Siemens AG, EUR 12,500", scenario)
            print(f"  Classified as: {result['category']} (confidence {result['confidence']})")
        except RateLimitExceeded as e:
            # Read structured data from the custom exception
            print(f"  Rate limited — will retry in {e.retry_after}s")
        except InvoiceClassificationError as e:
            print(f"  Classification failed: {e}")


# ─────────────────────────────────────────────────────────────────
# SECTION 7: Exception chaining — preserve the original cause
# raise NewError(...) from original_error keeps the full history
# visible in the traceback. Without 'from e', the original cause
# is lost and debugging becomes much harder.
# ─────────────────────────────────────────────────────────────────

def get_acdoca_balance(company_code: str) -> float:
    conn = FakeRFCConnection("S4H_PROD")
    conn.connect()
    try:
        result = conn.query("ACDOCA", company_code)
        return result["balance"]
    except ConnectionError as e:
        # Wrap the low-level error in a domain error, preserving the original
        raise ACDOCAConnectionError(
            f"Cannot fetch balance for company code {company_code}"
        ) from e   # 'from e' chains: caller sees both errors in the traceback
    finally:
        conn.close()


def demo_exception_chaining():
    print("\n── DEMO 7: Exception chaining — 'raise X from Y' ──")
    try:
        balance = get_acdoca_balance("9999")   # triggers ConnectionError → ACDOCAConnectionError
    except ACDOCAConnectionError as e:
        print(f"  Caught: {type(e).__name__}: {e}")
        if e.__cause__:
            print(f"  Original cause: {type(e.__cause__).__name__}: {e.__cause__}")


# ─────────────────────────────────────────────────────────────────
# SECTION 8: Retry with exponential backoff
# Rate limits and transient timeouts are expected in AI pipelines.
# Retry with jitter avoids thundering-herd when many threads all
# hit the limit at the same moment and retry at exactly the same time.
# ─────────────────────────────────────────────────────────────────

def classify_with_retry(invoice_id: str, text: str, max_attempts: int = 3) -> str:
    for attempt in range(1, max_attempts + 1):
        try:
            # Simulate: first two attempts hit rate limit, third succeeds
            scenario = "rate_limit" if attempt < 3 else "success"
            result = simulate_llm_classify(text, scenario)
            return result["category"]
        except RateLimitExceeded as e:
            if attempt == max_attempts:
                raise   # exhausted retries — let it propagate
            # Jitter prevents all threads retrying at the exact same second
            wait = min(e.retry_after, 2 ** attempt) + random.uniform(0, 0.5)
            print(f"  [{invoice_id}] Rate limit (attempt {attempt}/{max_attempts}) — waiting {wait:.1f}s")
            time.sleep(0.1)   # shortened for demo; use actual wait in production
        except InvoiceClassificationError:
            if attempt == max_attempts:
                raise
            wait = 2 ** attempt
            print(f"  [{invoice_id}] Classification error (attempt {attempt}/{max_attempts}) — waiting {wait}s")
            time.sleep(0.1)
    return "UNCLASSIFIED"


def demo_retry():
    print("\n── DEMO 8: Retry with exponential backoff ──")
    category = classify_with_retry("INV-001", "Invoice from SAP SE, EUR 5,000")
    print(f"  Final result: {category}")


# ─────────────────────────────────────────────────────────────────
# SECTION 9: Batch processing — partial failure isolation
# One invoice failing must not stop the remaining 399.
# Each item gets its own try/except. The results list captures
# both successes and failures for review after the batch completes.
# ─────────────────────────────────────────────────────────────────

INVOICES = [
    {"id": "INV-001", "text": "Siemens AG — hardware, EUR 12,500", "fail": "success"},
    {"id": "INV-002", "text": "SAP SE — software license, EUR 50,000", "fail": "timeout"},
    {"id": "INV-003", "text": "Bosch GmbH — service, EUR 3,200", "fail": "success"},
    {"id": "INV-004", "text": "BASF AG — chemicals, EUR 8,750", "fail": "malformed_json"},
    {"id": "INV-005", "text": "Bayer AG — R&D supplies, EUR 1,100", "fail": "success"},
]


def classify_batch(invoices: list) -> list:
    results = []
    for inv in invoices:
        try:
            result = simulate_llm_classify(inv["text"], inv["fail"])
            results.append({
                "id": inv["id"],
                "category": result["category"],
                "status": "ok"
            })
            print(f"  ✓ {inv['id']} → {result['category']}")
        except Exception as e:
            # Log and mark — but continue to the next invoice
            print(f"  ✗ {inv['id']} → failed: {type(e).__name__}: {e}")
            results.append({
                "id": inv["id"],
                "category": "MANUAL_REVIEW",
                "status": "error",
                "error": str(e)
            })
    return results


def demo_batch():
    print("\n── DEMO 9: Batch processing — partial failures ──")
    results = classify_batch(INVOICES)
    ok = [r for r in results if r["status"] == "ok"]
    errors = [r for r in results if r["status"] == "error"]
    print(f"\n  Batch complete: {len(ok)} classified, {len(errors)} need manual review")
    if errors:
        print("  Manual review queue:", [r["id"] for r in errors])


# ─────────────────────────────────────────────────────────────────
# SECTION 10: The silent swallow — what NOT to do
# Empty except blocks or bare pass hide failures completely.
# This is included as a negative example to recognise the anti-pattern.
# ─────────────────────────────────────────────────────────────────

def demo_anti_pattern():
    print("\n── DEMO 10: Anti-pattern — silent exception swallow ──")

    # Anti-pattern 1: empty except — error disappears with no trace
    try:
        result = int("not_a_number")
    except Exception:
        pass   # you will never know this failed

    print("  Code continues after silent failure — result is undefined")

    # Anti-pattern 2: wrong message regardless of actual error
    try:
        result = int("also_not_a_number")
    except Exception:
        print("  Error: division by zero")   # wrong — the error is ValueError

    print("  Minimum fix: always log the exception type and message")


if __name__ == "__main__":
    demo_no_handling()
    demo_broad_except()
    demo_broad_except_value_error()
    demo_specific_except(raw_a="4", raw_b="t")   # ValueError case
    demo_specific_except(raw_a="5", raw_b="0")   # ZeroDivisionError case
    demo_specific_except(raw_a="8", raw_b="2")   # Success case
    demo_finally()
    demo_finally_success()
    demo_else()
    demo_custom_exceptions()
    demo_exception_chaining()
    demo_retry()
    demo_batch()
    demo_anti_pattern()
