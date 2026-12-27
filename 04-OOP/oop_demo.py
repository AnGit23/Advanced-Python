"""
Chapter 04 — Object-Oriented Programming: Classes, Objects, and Methods
Demos follow the progression from the Telusko tutorial screenshots:
  1. Basic class + method, calling via class vs object
  2. __init__ with hardcoded values — proves it fires once per object
  3. Instance variables — different values per object
  4. Class variables — shared across all objects
  5. Static methods — validation helpers
  6. Class methods — alternative constructors from different input shapes
  7. SAP FI: complete InvoiceDocument class with all concepts
"""


# =============================================================================
# DEMO 1 — Basic class + method (no __init__, hardcoded config)
# Shows: class syntax, method with self, two ways to call a method
# =============================================================================

class computer_v1:
    def config(self, name):
        print(f"[{name}] i7, 16GB, 1TB")


def demo_basic_class():
    print("=" * 60)
    print("DEMO 1 — Basic class + method")
    print("=" * 60)

    com1 = computer_v1()
    com2 = computer_v1()

    # Form 1 — explicit: pass the object as the first argument
    print("Form 1 (explicit):")
    computer_v1.config(com1, "com1")
    computer_v1.config(com2, "com2")

    # Form 2 — shorthand: Python passes the object as self automatically
    print("Form 2 (shorthand):")
    com1.config("com1")
    com2.config("com2")

    # Both produce the same output — Form 2 is preferred


# =============================================================================
# DEMO 2 — __init__ with hardcoded values
# Shows: __init__ fires automatically on creation, once per object
# =============================================================================

class computer_v2:
    def __init__(self):
        print("  __init__ called")   # proves it runs at creation time
        self.cpu = "i5"
        self.ram = "16GB"
        self.ssd = "1TB"

    def config(self):
        print(f"  config: {self.cpu} | {self.ram} | {self.ssd}")


def demo_init_hardcoded():
    print("\n" + "=" * 60)
    print("DEMO 2 — __init__ with hardcoded values")
    print("=" * 60)
    print("Creating com1:")
    com1 = computer_v2()     # __init__ fires here
    print("Creating com2:")
    com2 = computer_v2()     # __init__ fires again — once per object

    # Both objects get the same config because values are hardcoded
    com1.config()
    com2.config()

    # Accessing instance variables directly
    print(f"com1.cpu = {com1.cpu}")
    print(f"com2.cpu = {com2.cpu}")


# =============================================================================
# DEMO 3 — Instance variables via __init__ parameters
# Shows: each object gets its own independent values
# =============================================================================

class computer_v3:
    def __init__(self, cpu: str, ram: str, ssd: str):
        self.cpu = cpu    # instance variable — belongs to this object only
        self.ram = ram
        self.ssd = ssd

    def config(self):
        print(f"  config: {self.cpu} | {self.ram} | {self.ssd}")


def demo_instance_variables():
    print("\n" + "=" * 60)
    print("DEMO 3 — Instance variables")
    print("=" * 60)

    com1 = computer_v3("i5", "16GB", "512GB")
    com2 = computer_v3("i9", "96GB", "2TB")

    print("com1:", end="")
    com1.config()
    print("com2:", end="")
    com2.config()

    # Modifying one object does not affect the other
    com1.cpu = "i7"
    print("\nAfter changing com1.cpu to i7:")
    print("com1:", end="")
    com1.config()
    print("com2:", end="")
    com2.config()   # unchanged


# =============================================================================
# DEMO 4 — Class variables (static variables)
# Shows: shared data lives at class level; instance variables shadow class variables
# =============================================================================

class computer_v4:
    brand = "Dell"       # class variable — shared by all computers

    def __init__(self, cpu: str, ram: str):
        self.cpu = cpu   # instance variable
        self.ram = ram


def demo_class_variables():
    print("\n" + "=" * 60)
    print("DEMO 4 — Class variables (static variables)")
    print("=" * 60)

    com1 = computer_v4("i5", "16GB")
    com2 = computer_v4("i9", "96GB")

    # Class variable accessible via class name or any instance
    print(f"computer_v4.brand = {computer_v4.brand}")
    print(f"com1.brand        = {com1.brand}")
    print(f"com2.brand        = {com2.brand}")

    # Changing the class variable affects all instances
    computer_v4.brand = "HP"
    print("\nAfter computer_v4.brand = 'HP':")
    print(f"com1.brand = {com1.brand}")   # HP
    print(f"com2.brand = {com2.brand}")   # HP

    # WARNING: assigning via an instance creates a shadow instance variable
    # It does NOT change the class variable for other objects
    com1.brand = "Lenovo"
    print("\nAfter com1.brand = 'Lenovo' (shadow, not class change):")
    print(f"com1.brand        = {com1.brand}")          # Lenovo (instance shadow)
    print(f"com2.brand        = {com2.brand}")          # HP (class variable unchanged)
    print(f"computer_v4.brand = {computer_v4.brand}")   # HP (class variable unchanged)


# =============================================================================
# DEMO 5 — Static methods
# Shows: utility functions that need no object or class state
# =============================================================================

class InvoiceValidator:
    @staticmethod
    def validate_amount(amount: float) -> bool:
        return isinstance(amount, (int, float)) and amount > 0

    @staticmethod
    def is_valid_doc_type(doc_type: str) -> bool:
        return doc_type in {"ZR", "DR", "KR"}

    @staticmethod
    def format_amount(amount: float) -> str:
        return f"{amount:,.2f} EUR"


def demo_static_methods():
    print("\n" + "=" * 60)
    print("DEMO 5 — Static methods")
    print("=" * 60)

    # Call via class name — no object needed
    test_amounts = [15_000.00, -500.00, 0, "abc"]
    for amount in test_amounts:
        valid = InvoiceValidator.validate_amount(amount)
        print(f"  validate_amount({amount!r:>10}) → {valid}")

    print()
    test_types = ["ZR", "KR", "DR", "XX", "SA"]
    for dt in test_types:
        valid = InvoiceValidator.is_valid_doc_type(dt)
        print(f"  is_valid_doc_type({dt!r}) → {valid}")

    print()
    print(f"  format_amount(15000) → {InvoiceValidator.format_amount(15_000)}")


# =============================================================================
# DEMO 6 — Class methods (alternative constructors)
# Shows: building objects from different input shapes using @classmethod
# =============================================================================

class InvoiceDocument:
    COMPANY_CODE = "1000"
    HIGH_VALUE_THRESHOLD = 100_000.00

    def __init__(self, doc_number: str, vendor_id: str, amount: float, doc_type: str):
        self.doc_number = doc_number
        self.vendor_id = vendor_id
        self.amount = amount
        self.doc_type = doc_type

    def classify(self) -> str:
        if self.amount > InvoiceDocument.HIGH_VALUE_THRESHOLD:
            return "HIGH_VALUE"
        return "STANDARD"

    def __str__(self) -> str:
        return (
            f"InvoiceDocument("
            f"doc={self.doc_number}, vendor={self.vendor_id}, "
            f"amount={self.amount:,.2f}, type={self.doc_type})"
        )

    @classmethod
    def from_dict(cls, data: dict) -> "InvoiceDocument":
        # LLM API responses arrive with clean, predictable keys
        return cls(data["doc_number"], data["vendor_id"], data["amount"], data["doc_type"])

    @classmethod
    def from_acdoca_row(cls, row: dict) -> "InvoiceDocument":
        # ACDOCA query results use SAP technical field names
        return cls(row["BELNR"], row["LIFNR"], float(row["WRBTR"]), row["BLART"])


def demo_class_methods():
    print("\n" + "=" * 60)
    print("DEMO 6 — Class methods (alternative constructors)")
    print("=" * 60)

    # Standard constructor
    inv1 = InvoiceDocument("1800123456", "V-1234", 15_000.00, "ZR")
    print(f"Standard constructor: {inv1}")

    # From an LLM API response (clean JSON-like dict)
    llm_response = {
        "doc_number": "1800123457",
        "vendor_id": "V-9999",
        "amount": 250_000.00,
        "doc_type": "DR",
    }
    inv2 = InvoiceDocument.from_dict(llm_response)
    print(f"from_dict:           {inv2}")

    # From an ACDOCA table row (SAP field names)
    acdoca_row = {
        "BELNR": "1800123458",
        "LIFNR": "V-5555",
        "WRBTR": "8500.00",
        "BLART": "KR",
    }
    inv3 = InvoiceDocument.from_acdoca_row(acdoca_row)
    print(f"from_acdoca_row:     {inv3}")

    print()
    for inv in [inv1, inv2, inv3]:
        print(f"  {inv.doc_number} → {inv.classify()}")


# =============================================================================
# DEMO 7 — Complete InvoiceDocument with all concepts
# Shows: class variables + instance variables + instance/static/class methods
#        in one coherent SAP FI invoice classification pipeline
# =============================================================================

class FullInvoiceDocument:
    # Class variables — same for every invoice processed in this run
    COMPANY_CODE = "1000"
    FISCAL_YEAR = "2024"
    HIGH_VALUE_THRESHOLD = 100_000.00
    VALID_DOC_TYPES = {"ZR", "DR", "KR"}

    _processed_count = 0   # tracks how many invoices were created this session

    def __init__(self, doc_number: str, vendor_id: str, amount: float, doc_type: str):
        # Validate before storing — static methods can be called here too
        if not FullInvoiceDocument.validate_amount(amount):
            raise ValueError(f"Invalid amount: {amount}")
        if not FullInvoiceDocument.is_valid_doc_type(doc_type):
            raise ValueError(f"Invalid doc type: {doc_type}. Must be one of {FullInvoiceDocument.VALID_DOC_TYPES}")

        self.doc_number = doc_number
        self.vendor_id = vendor_id
        self.amount = amount
        self.doc_type = doc_type

        FullInvoiceDocument._processed_count += 1

    # ----- Instance methods -----

    def classify(self) -> str:
        if self.amount > FullInvoiceDocument.HIGH_VALUE_THRESHOLD:
            return "HIGH_VALUE"
        return "STANDARD"

    def to_dict(self) -> dict:
        return {
            "doc_number": self.doc_number,
            "vendor_id": self.vendor_id,
            "amount": self.amount,
            "doc_type": self.doc_type,
            "classification": self.classify(),
            "company_code": FullInvoiceDocument.COMPANY_CODE,
            "fiscal_year": FullInvoiceDocument.FISCAL_YEAR,
        }

    def __str__(self) -> str:
        return (
            f"Invoice {self.doc_number} | {self.vendor_id} | "
            f"{self.amount:>12,.2f} EUR | {self.doc_type} | {self.classify()}"
        )

    # ----- Static methods -----

    @staticmethod
    def validate_amount(amount: float) -> bool:
        return isinstance(amount, (int, float)) and amount > 0

    @staticmethod
    def is_valid_doc_type(doc_type: str) -> bool:
        return doc_type in FullInvoiceDocument.VALID_DOC_TYPES

    # ----- Class methods -----

    @classmethod
    def from_dict(cls, data: dict) -> "FullInvoiceDocument":
        return cls(data["doc_number"], data["vendor_id"], data["amount"], data["doc_type"])

    @classmethod
    def from_acdoca_row(cls, row: dict) -> "FullInvoiceDocument":
        return cls(row["BELNR"], row["LIFNR"], float(row["WRBTR"]), row["BLART"])

    @classmethod
    def processed_count(cls) -> int:
        return cls._processed_count


def demo_full_sap_fi():
    print("\n" + "=" * 60)
    print("DEMO 7 — Full InvoiceDocument: SAP FI pipeline")
    print("=" * 60)

    batch = [
        {"doc_number": "1800200001", "vendor_id": "V-1234", "amount": 15_000.00,  "doc_type": "ZR"},
        {"doc_number": "1800200002", "vendor_id": "V-9999", "amount": 250_000.00, "doc_type": "DR"},
        {"doc_number": "1800200003", "vendor_id": "V-5555", "amount": 8_500.00,   "doc_type": "KR"},
        {"doc_number": "1800200004", "vendor_id": "V-2222", "amount": 125_000.00, "doc_type": "ZR"},
    ]

    invoices = [FullInvoiceDocument.from_dict(row) for row in batch]

    print(f"{'Doc Number':<14} {'Vendor':<8} {'Amount':>14} {'Type':<5} {'Class'}")
    print("-" * 60)
    for inv in invoices:
        print(inv)

    print(f"\nTotal invoices processed this session: {FullInvoiceDocument.processed_count()}")
    print(f"Company code (class variable):         {FullInvoiceDocument.COMPANY_CODE}")

    # Static method used for pre-flight validation
    print("\nPre-flight validation:")
    print(f"  validate_amount(15000)   → {FullInvoiceDocument.validate_amount(15_000)}")
    print(f"  validate_amount(-1)      → {FullInvoiceDocument.validate_amount(-1)}")
    print(f"  is_valid_doc_type('ZR')  → {FullInvoiceDocument.is_valid_doc_type('ZR')}")
    print(f"  is_valid_doc_type('SA')  → {FullInvoiceDocument.is_valid_doc_type('SA')}")

    # Validation failure
    print("\nCreating invalid invoice (bad amount):")
    try:
        bad = FullInvoiceDocument("1800200005", "V-9999", -500.00, "ZR")
    except ValueError as e:
        print(f"  Caught: {e}")

    print("\nCreating invalid invoice (bad doc type):")
    try:
        bad = FullInvoiceDocument("1800200006", "V-9999", 5_000.00, "XX")
    except ValueError as e:
        print(f"  Caught: {e}")


# =============================================================================
# DEMO 8 — __new__: the actual constructor
# Shows: __new__ fires before __init__, takes cls not self, Singleton pattern
# =============================================================================

class Abc:
    def __init__(self):
        print("  init called")

    def show(self):
        print("  in show")


class AbcWithNew:
    def __new__(cls):
        print("  constructor called")
        return super().__new__(cls)   # allocate memory and return blank object

    def __init__(self):
        print("  init called")        # runs after __new__ returns the object

    def show(self):
        print("  in show")


def demo_new_method():
    print("\n" + "=" * 60)
    print("DEMO 8 — __new__: the actual constructor")
    print("=" * 60)

    # Normal object creation — __new__ then __init__ run automatically
    print("\n--- Normal: Abc() ---")
    obj1 = Abc()       # __init__ fires automatically
    obj1.show()

    # Direct __new__ call — creates object without calling __init__
    print("\n--- Abc.__new__(Abc) skips __init__ ---")
    obj2 = Abc.__new__(Abc)
    obj2.show()        # works — object exists in memory, just not initialised

    # Class with custom __new__ — observe the sequence
    print("\n--- Custom __new__: sequence is __new__ → __init__ ---")
    obj3 = AbcWithNew()
    obj3.show()

    # Direct __new__ on custom class — __init__ not called automatically
    print("\n--- AbcWithNew.__new__(AbcWithNew): __init__ not called ---")
    obj4 = AbcWithNew.__new__(AbcWithNew)
    obj4.__init__()    # must call manually if you need initialisation
    obj4.show()

    # Singleton pattern — the most common real-world use of __new__
    print("\n--- Singleton: only one instance ever created ---")

    class SingleInvoiceClassifier:
        _instance = None

        def __new__(cls):
            if cls._instance is None:
                print("  creating the one and only instance")
                cls._instance = super().__new__(cls)
            else:
                print("  returning the existing instance")
            return cls._instance

        def classify(self, amount: float) -> str:
            return "HIGH_VALUE" if amount > 100_000 else "STANDARD"

    s1 = SingleInvoiceClassifier()
    s2 = SingleInvoiceClassifier()
    s3 = SingleInvoiceClassifier()

    print(f"  s1 is s2: {s1 is s2}")     # True — same object
    print(f"  s2 is s3: {s2 is s3}")     # True — always the same instance
    print(f"  classify 250000: {s1.classify(250_000)}")


# =============================================================================
# Entry point
# =============================================================================

if __name__ == "__main__":
    demo_basic_class()
    demo_init_hardcoded()
    demo_instance_variables()
    demo_class_variables()
    demo_static_methods()
    demo_class_methods()
    demo_full_sap_fi()
    demo_new_method()
