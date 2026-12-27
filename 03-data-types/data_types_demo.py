"""
Chapter 03 — Data Types: List, Tuple, Set, Dictionary
Demonstrates creation, reading, mutation, and operations for each type,
with SAP FI invoice-classifier scenarios throughout.

Run the full file, or run individual sections by calling the demo functions.
"""


# ─────────────────────────────────────────────────────────────────
# SECTION 1: LIST — ordered, mutable, duplicates allowed
# Use for batches, queues, or any ordered collection that changes.
# ─────────────────────────────────────────────────────────────────

def demo_list():
    print("\n══ LIST ══════════════════════════════════════════════")

    # --- Create ---
    invoices = []                                      # empty list
    company_codes = ["1000", "2000", "3000", "4000"]   # literal

    # list comprehension — build from a rule
    amounts = [100.0 * i for i in range(1, 6)]         # [100.0, 200.0, ..., 500.0]

    # --- Read ---
    print("First company code :", company_codes[0])    # "1000"
    print("Last company code  :", company_codes[-1])   # "4000"
    print("Slice [1:3]        :", company_codes[1:3])  # ["2000", "3000"]
    print("Length             :", len(company_codes))  # 4
    print("'2000' in list     :", "2000" in company_codes)  # True

    # --- Mutate ---
    results = ["AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE"]
    results.append("SERVICE_RECEIPT")          # add to end
    results.extend(["MANUAL_REVIEW", "AP_INVOICE"])  # add multiple
    results.insert(0, "PENDING")               # insert at index 0

    results.remove("PENDING")                  # remove first occurrence by value
    popped = results.pop()                     # remove and return last item
    print("Popped item        :", popped)

    # --- Aggregate ---
    amounts = [1200.0, 500.0, 8750.0, 500.0, 3200.0]
    print("Count of 500.0     :", amounts.count(500.0))   # 2
    print("Index of 8750.0    :", amounts.index(8750.0))  # 2
    print("Min                :", min(amounts))            # 500.0
    print("Max                :", max(amounts))            # 8750.0
    print("Sum                :", sum(amounts))            # 14150.0
    print("Sorted (new list)  :", sorted(amounts))        # original unchanged

    amounts.sort(reverse=True)                 # sort in place, descending
    print("After sort desc    :", amounts)

    # --- SAP FI: build a batch result list ---
    invoices = [
        {"id": "INV-001", "text": "Siemens hardware"},
        {"id": "INV-002", "text": "SAP license"},
        {"id": "INV-003", "text": "Bosch service"},
    ]
    batch_results = []
    fake_categories = ["AP_INVOICE", "AP_INVOICE", "SERVICE_RECEIPT"]
    for inv, cat in zip(invoices, fake_categories):
        batch_results.append({"id": inv["id"], "category": cat})

    print("\nBatch results:")
    for r in batch_results:
        print(f"  {r['id']} → {r['category']}")


# ─────────────────────────────────────────────────────────────────
# SECTION 2: TUPLE — ordered, immutable, duplicates allowed
# Use for fixed records that must never change and can be dict keys.
# ─────────────────────────────────────────────────────────────────

def demo_tuple():
    print("\n══ TUPLE ═════════════════════════════════════════════")

    # --- Create ---
    posting_key = ("1000", "2024", "001")   # (company_code, fiscal_year, period)

    # single-element tuple — trailing comma is mandatory
    single = ("1000",)
    not_a_tuple = ("1000")                   # just a string in parentheses
    print("Single tuple type  :", type(single))       # <class 'tuple'>
    print("Not-tuple type     :", type(not_a_tuple))  # <class 'str'>

    # from list
    codes_tuple = tuple(["1000", "2000", "3000"])

    # --- Read ---
    print("Index [0]          :", posting_key[0])          # "1000"
    print("Slice [:2]         :", posting_key[:2])         # ("1000", "2024")
    print("Length             :", len(posting_key))        # 3
    print("'2024' in tuple    :", "2024" in posting_key)   # True
    print("Count of '1000'    :", posting_key.count("1000"))  # 1

    # --- Unpack ---
    company, year, period = posting_key        # assign each element to a variable
    print(f"Unpacked: company={company}, year={year}, period={period}")

    # --- Immutability: tuples as dict keys (lists cannot be dict keys) ---
    # Lists are mutable → not hashable → cannot be dict keys
    # Tuples are immutable → hashable → can be dict keys
    acdoca_cache = {}
    acdoca_cache[("1000", "2024")] = 1_234_567.89   # valid — tuple as key
    acdoca_cache[("2000", "2024")] = 987_654.32
    print("Cache lookup       :", acdoca_cache[("1000", "2024")])

    # --- SAP FI: return multiple values from a function ---
    def get_posting_summary(company_code: str):
        # functions naturally return tuples when returning multiple values
        total_debit = 500_000.0
        total_credit = 500_000.0
        balanced = total_debit == total_credit
        return total_debit, total_credit, balanced   # returns a tuple

    debit, credit, ok = get_posting_summary("1000")
    print(f"Posting: debit={debit}, credit={credit}, balanced={ok}")


# ─────────────────────────────────────────────────────────────────
# SECTION 3: SET — unordered, unique items, no index access
# Use for deduplication, O(1) membership check, and set algebra.
# ─────────────────────────────────────────────────────────────────

def demo_set():
    print("\n══ SET ═══════════════════════════════════════════════")

    # --- Create ---
    # curly braces with values — NOT empty ({} creates a dict)
    allowed_categories = {"AP_INVOICE", "CREDIT_MEMO", "SERVICE_RECEIPT", "MANUAL_REVIEW"}

    # empty set — must use set() constructor
    seen_vendors = set()

    # from list — deduplication happens automatically
    raw = ["AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE", "AP_INVOICE", "CREDIT_MEMO"]
    unique = set(raw)
    print("Unique categories  :", unique)   # {AP_INVOICE, CREDIT_MEMO}
    print("Duplicates removed :", len(raw) - len(unique))  # 3

    # --- Mutate ---
    tags = {"urgent", "ap"}
    tags.add("reviewed")                   # add one item
    tags.update(["high_value", "urgent"])  # add multiple; "urgent" already there, ignored
    tags.remove("ap")                      # raises KeyError if missing
    tags.discard("missing_tag")            # no error if missing — safer

    # --- Set algebra ---
    classified   = {"INV-001", "INV-002", "INV-003", "INV-004"}
    failed       = {"INV-003", "INV-005"}
    all_invoices = {"INV-001", "INV-002", "INV-003", "INV-004", "INV-005"}

    print("\nSet algebra:")
    print("Union (|)              :", classified | failed)
    print("Intersection (&)       :", classified & failed)       # in both
    print("Difference (all-class) :", all_invoices - classified)  # not yet classified
    print("Classified & clean     :", classified - failed)        # classified, no errors
    print("Symmetric diff (^)     :", classified ^ all_invoices)  # in exactly one set
    print("failed ⊆ all           :", failed.issubset(all_invoices))  # True

    # --- O(1) membership vs O(n) for list ---
    # For small collections the difference is negligible.
    # For thousands of invoice IDs checked in a tight loop, set is significantly faster.
    processed_ids = set()
    incoming = ["INV-001", "INV-002", "INV-001", "INV-003", "INV-002"]
    for inv_id in incoming:
        if inv_id in processed_ids:
            print(f"  Skipping duplicate: {inv_id}")
            continue
        processed_ids.add(inv_id)
        print(f"  Processing: {inv_id}")

    # --- SAP FI: validate LLM category against allowed values ---
    llm_response_category = "CREDIT_NOTE"   # LLM hallucinated a non-standard category
    if llm_response_category not in allowed_categories:
        print(f"\n  '{llm_response_category}' is not a valid category — sending to MANUAL_REVIEW")


# ─────────────────────────────────────────────────────────────────
# SECTION 4: DICTIONARY — key-value mapping, ordered (3.7+)
# Use for structured records, JSON responses, and config.
# ─────────────────────────────────────────────────────────────────

def demo_dict():
    print("\n══ DICT ══════════════════════════════════════════════")

    # --- Create ---
    invoice = {
        "id": "INV-2024-001",
        "vendor": "Siemens AG",
        "amount": 12500.0,
        "currency": "EUR",
        "category": None
    }

    # dict comprehension
    amount_by_id = {f"INV-{i:03}": 100.0 * i for i in range(1, 6)}
    print("Dict comprehension :", amount_by_id)

    # --- Read ---
    print("vendor (direct)    :", invoice["vendor"])
    print("category (get)     :", invoice.get("category"))            # None
    print("missing (get+def)  :", invoice.get("confidence", 0.0))    # 0.0
    print("'amount' in dict   :", "amount" in invoice)               # True
    print("Keys               :", list(invoice.keys()))
    print("Values             :", list(invoice.values()))

    # Iterate
    print("\nAll fields:")
    for key, value in invoice.items():
        print(f"  {key}: {value}")

    # --- Mutate ---
    invoice["category"] = "AP_INVOICE"           # add new key
    invoice["amount"] = 12750.0                  # update existing key

    invoice.update({"confidence": 0.94, "reviewed": False})  # add/update multiple

    removed = invoice.pop("reviewed")            # remove and return value
    print("\nRemoved 'reviewed':", removed)

    invoice.setdefault("retries", 0)             # set only if key absent
    invoice.setdefault("retries", 99)            # no effect — key already there
    print("retries (setdefault):", invoice["retries"])  # 0

    # --- Nested dict — LLM API response shape ---
    # Simulated OpenAI response structure
    llm_response = {
        "choices": [
            {
                "message": {
                    "content": '{"category": "AP_INVOICE", "confidence": 0.94}'
                }
            }
        ],
        "usage": {"prompt_tokens": 150, "completion_tokens": 30}
    }
    import json
    content = llm_response["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    print("\nLLM category       :", parsed["category"])
    print("LLM confidence     :", parsed["confidence"])
    print("Tokens used        :", llm_response["usage"]["prompt_tokens"])

    # --- SAP FI: enrich a dict as the invoice moves through the pipeline ---
    inv = {"id": "INV-001", "vendor_id": "V-123", "amount": 12500.0}
    # Stage 1: LLM classification
    inv["category"] = "AP_INVOICE"
    inv["confidence"] = 0.94
    # Stage 2: ACDOCA check
    inv["acdoca_status"] = "POSTED"
    inv["posting_date"] = "2024-12-01"
    print("\nEnriched invoice:", inv)


# ─────────────────────────────────────────────────────────────────
# SECTION 5: Comparison — same task with each type
# Shows concretely what each type can and cannot do.
# ─────────────────────────────────────────────────────────────────

def demo_comparison():
    print("\n══ COMPARISON ════════════════════════════════════════")
    data = ["AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE"]

    as_list  = list(data)
    as_tuple = tuple(data)
    as_set   = set(data)
    as_dict  = {item: i for i, item in enumerate(data)}

    print("list  :", as_list)    # ["AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE"]
    print("tuple :", as_tuple)   # ("AP_INVOICE", "CREDIT_MEMO", "AP_INVOICE")
    print("set   :", as_set)     # {"AP_INVOICE", "CREDIT_MEMO"} — no duplicates
    print("dict  :", as_dict)    # {"AP_INVOICE": 2, "CREDIT_MEMO": 1}

    print("\nMembership check:")
    print("'AP_INVOICE' in list  :", "AP_INVOICE" in as_list)   # True (O(n))
    print("'AP_INVOICE' in set   :", "AP_INVOICE" in as_set)    # True (O(1))
    print("'AP_INVOICE' in dict  :", "AP_INVOICE" in as_dict)   # True (O(1) — checks keys)

    print("\nMutation:")
    as_list.append("MANUAL_REVIEW")
    print("list after append:", as_list)
    try:
        as_tuple[0] = "MANUAL_REVIEW"
    except TypeError as e:
        print("tuple mutation    :", e)   # 'tuple' object does not support item assignment


if __name__ == "__main__":
    demo_list()
    demo_tuple()
    demo_set()
    demo_dict()
    demo_comparison()
