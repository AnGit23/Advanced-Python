# ─────────────────────────────────────────────────────────────
# Chapter 06 — Polymorphism via Duck Typing
# Run:  python polymorphism_demo.py
# ─────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────
# Demo 1 — The tutorial example: Laptop and Desktop both quack
# ─────────────────────────────────────────────────────────────
print("=" * 55)
print("Demo 1 — Duck typing: same method, different classes")
print("=" * 55)

class Laptop:          # #Duck — has build()
    def build(self):
        print("Laptop builds")


class Desktop:         # #crow — also has build()
    def build(self):
        print("Desktop builds")


class Alien:
    # type hint ': Laptop' is documentation only — Python does NOT enforce it
    def code(self, machine: Laptop):
        print("Alien Building..")
        machine.build()   # only requirement: machine must have build()


asus_rog = Laptop()
beast    = Desktop()
navin    = Alien()

navin.code(asus_rog)   # Laptop — works
navin.code(beast)      # Desktop — also works (duck typing)


# ─────────────────────────────────────────────────────────────
# Demo 2 — Type hint is NOT enforced at runtime
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 2 — Type hint is documentation, not a contract")
print("=" * 55)

class BrokenLaptop:
    # same class name has nothing to do with it — what matters is the method
    def build(self):
        print("BrokenLaptop still builds (duck test passes)")


custom_machine = BrokenLaptop()
navin.code(custom_machine)   # hint said Laptop; runtime doesn't care

print()
print("Python never rejected BrokenLaptop — it only checks for build()")


# ─────────────────────────────────────────────────────────────
# Demo 3 — Duck test fails: Tablet has no build()
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 3 — Tablet has no build() → AttributeError")
print("=" * 55)

class Tablet:
    def open_pdf(self):   # unrelated method — Tablet is not a duck
        print("Opening PDF")


lenovo_tab = Tablet()

try:
    navin.code(lenovo_tab)
except AttributeError as e:
    print(f"AttributeError: {e}")
    print("Tablet is not a duck — it cannot build()")


# ─────────────────────────────────────────────────────────────
# Demo 4 — hasattr() for safe duck typing
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 4 — hasattr() checks before calling")
print("=" * 55)

def safe_build(machine):
    if hasattr(machine, "build"):
        machine.build()
    else:
        print(f"{type(machine).__name__} has no build() — skipping")


safe_build(asus_rog)    # Laptop  → builds
safe_build(lenovo_tab)  # Tablet  → skipped


# ─────────────────────────────────────────────────────────────
# Demo 5 — SAP FI: three document types, one post() interface
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 5 — SAP FI duck typing: post_all() on mixed documents")
print("=" * 55)


class InvoiceDocument:
    def __init__(self, doc_number, amount):
        self.doc_number = doc_number
        self.amount     = amount

    def post(self):
        print(f"InvoiceDocument {self.doc_number}: "
              f"posting EUR {self.amount:,.2f} to ACDOCA")


class PaymentDocument:
    def __init__(self, doc_number, payment_method):
        self.doc_number     = doc_number
        self.payment_method = payment_method

    def post(self):
        print(f"PaymentDocument {self.doc_number}: "
              f"clearing via {self.payment_method}")


class JournalEntry:
    def __init__(self, doc_number, description):
        self.doc_number  = doc_number
        self.description = description

    def post(self):
        print(f"JournalEntry {self.doc_number}: "
              f"manual posting — {self.description}")


def post_all(documents):
    # duck typing: works for any object that has post()
    # no inheritance, no base class required
    for doc in documents:
        doc.post()


batch = [
    InvoiceDocument("5100001234", 142_500.00),
    PaymentDocument("1500005678", "SEPA"),
    JournalEntry("0000000099", "FX revaluation Q4"),
    InvoiceDocument("5100001235", 8_200.00),
]

post_all(batch)


# ─────────────────────────────────────────────────────────────
# Demo 6 — SAP FI: LLM backend swapping via duck typing
# ─────────────────────────────────────────────────────────────
print()
print("=" * 55)
print("Demo 6 — Classifier duck typing: swap LLM without code change")
print("=" * 55)


class OpenAIClassifier:
    def classify(self, doc_text: str) -> str:
        return "HIGH_VALUE"   # simulated OpenAI response


class AnthropicClassifier:
    def classify(self, doc_text: str) -> str:
        return "STANDARD"     # simulated Anthropic response


class RuleBasedClassifier:
    def classify(self, doc_text: str) -> str:
        return "HIGH_VALUE" if "142500" in doc_text else "STANDARD"


def run_pipeline(classifier, documents):
    # only requirement: classifier must have classify(doc_text)
    for doc in documents:
        result = classifier.classify(doc["text"])
        print(f"  {doc['doc_number']}: {result}")


invoices = [
    {"doc_number": "5100001234", "text": "vendor ABC amount 142500"},
    {"doc_number": "5100001235", "text": "vendor XYZ amount 8200"},
]

print("Using OpenAIClassifier:")
run_pipeline(OpenAIClassifier(), invoices)

print("Using RuleBasedClassifier:")
run_pipeline(RuleBasedClassifier(), invoices)

print()
print("Same pipeline function, different classifier objects — duck typing.")
