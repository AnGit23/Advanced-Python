"""
Chapter 05 — Inheritance: Reusing and Extending Classes
Demos follow the Telusko tutorial progression:
  1. Basic single-level inheritance — child inherits parent's method
  2. __init__ override gotcha — parent's init NOT called automatically
  3. super().__init__() — chaining parent's init
  4. super() for regular methods
  5. Multi-level inheritance (A → B → C)
  6. Multiple inheritance (A + B → C)
  7. MRO — inspecting the order
  8. Diamond problem — MRO solves it
  9. SAP FI: BaseDocument hierarchy with super() throughout
"""


# =============================================================================
# DEMO 1 — Basic single-level inheritance
# Shows: child inherits all parent methods automatically
# =============================================================================

class A:
    def __init__(self):
        print("  in A init")

    def f1(self):
        print("  f1 works")


class B(A):
    def __init__(self):
        print("  in B init")       # B's own init; A's is NOT called

    def f2(self):
        print("  f2 works")


def demo_basic_inheritance():
    print("=" * 60)
    print("DEMO 1 — Basic single-level inheritance")
    print("=" * 60)

    obj1 = B()           # only B's __init__ fires
    obj1.f1()            # f1 is defined in A — B inherits it, no extra code needed
    obj1.f2()            # f2 is B's own method


# =============================================================================
# DEMO 2 — The __init__ gotcha: parent's init is skipped
# Shows: B overrides __init__ → A's __init__ never fires
# =============================================================================

class Vehicle:
    def __init__(self, make: str, year: int):
        print(f"  Vehicle.__init__: make={make}, year={year}")
        self.make = make
        self.year = year

    def describe(self):
        print(f"  {self.make} ({self.year})")


class Car(Vehicle):
    def __init__(self, model: str):
        print(f"  Car.__init__: model={model}")
        self.model = model   # Vehicle's __init__ never ran — self.make is MISSING


def demo_init_gotcha():
    print("\n" + "=" * 60)
    print("DEMO 2 — The __init__ gotcha")
    print("=" * 60)

    car = Car("Corolla")
    print(f"  car.model = {car.model}")

    print("\n  Calling car.describe() — this will raise AttributeError")
    print("  because Vehicle.__init__ was never called (self.make not set):")
    try:
        car.describe()
    except AttributeError as e:
        print(f"  AttributeError: {e}")


# =============================================================================
# DEMO 3 — super().__init__() fixes the gotcha
# Shows: super() calls the parent's __init__ before continuing
# =============================================================================

class Vehicle2:
    def __init__(self, make: str, year: int):
        print(f"  Vehicle.__init__: make={make}, year={year}")
        self.make = make
        self.year = year

    def describe(self):
        print(f"  {self.make} ({self.year})")


class Car2(Vehicle2):
    def __init__(self, make: str, year: int, model: str):
        super().__init__(make, year)   # chain to parent first
        print(f"  Car.__init__: model={model}")
        self.model = model


def demo_super_init():
    print("\n" + "=" * 60)
    print("DEMO 3 — super().__init__() chains correctly")
    print("=" * 60)

    car = Car2("Toyota", 2023, "Corolla")
    car.describe()
    print(f"  car.model = {car.model}")


# =============================================================================
# DEMO 4 — super() for regular methods (not just __init__)
# Shows: super() can call parent's version of any overridden method
# =============================================================================

class A2:
    def __init__(self):
        print("  in A init")

    def f1(self):
        print("  f1 works")


class B2(A2):
    def __init__(self):
        super().__init__()     # calls A's __init__ first
        print("  in B init")

    def f2(self):
        super().f1()           # calls A's f1 from inside B's f2
        print("  f2 works")


def demo_super_method():
    print("\n" + "=" * 60)
    print("DEMO 4 — super() for regular methods")
    print("=" * 60)

    obj1 = B2()   # "in A init" then "in B init"
    obj1.f2()     # "f1 works" (via super) then "f2 works"


# =============================================================================
# DEMO 5 — Multi-level inheritance (A → B → C)
# Shows: super() chain runs all the way up
# =============================================================================

class A3:
    def __init__(self):
        super().__init__()     # always call super even at the top — good habit
        print("  A init")

    def feature_a(self):
        print("  feature A")


class B3(A3):
    def __init__(self):
        super().__init__()     # → A3.__init__
        print("  B init")

    def feature_b(self):
        print("  feature B")


class C3(B3):
    def __init__(self):
        super().__init__()     # → B3.__init__ → A3.__init__
        print("  C init")

    def feature_c(self):
        print("  feature C")


def demo_multilevel():
    print("\n" + "=" * 60)
    print("DEMO 5 — Multi-level inheritance (A → B → C)")
    print("=" * 60)

    obj = C3()
    print()
    obj.feature_a()   # from A — available via C because C → B → A
    obj.feature_b()   # from B
    obj.feature_c()   # C's own


# =============================================================================
# DEMO 6 — Multiple inheritance (C inherits from A and B)
# Shows: syntax class C(A, B), MRO controls which method wins
# =============================================================================

class FI_Module:
    def post_to_ledger(self):
        print("  FI_Module: posting to FI ledger (ACDOCA)")


class CO_Module:
    def post_to_controlling(self):
        print("  CO_Module: posting to CO (COSP)")


class FI_CO_Document(FI_Module, CO_Module):
    """Inherits from both FI and CO — posts to both ledgers."""
    pass


def demo_multiple_inheritance():
    print("\n" + "=" * 60)
    print("DEMO 6 — Multiple inheritance (FI_CO_Document)")
    print("=" * 60)

    doc = FI_CO_Document()
    doc.post_to_ledger()       # from FI_Module
    doc.post_to_controlling()  # from CO_Module
    print(f"\n  MRO: {[c.__name__ for c in FI_CO_Document.__mro__]}")


# =============================================================================
# DEMO 7 — MRO: same method name in two parents, left-to-right wins
# =============================================================================

class X:
    def hello(self):
        print("  X.hello")

class Y:
    def hello(self):
        print("  Y.hello")

class Z(X, Y):   # X listed first → X.hello wins
    pass

class ZReversed(Y, X):   # Y listed first → Y.hello wins
    pass


def demo_mro():
    print("\n" + "=" * 60)
    print("DEMO 7 — MRO: left-to-right determines winner")
    print("=" * 60)

    Z().hello()          # X.hello — X comes first
    ZReversed().hello()  # Y.hello — Y comes first now

    print(f"\n  Z.__mro__:        {[c.__name__ for c in Z.__mro__]}")
    print(f"  ZReversed.__mro__: {[c.__name__ for c in ZReversed.__mro__]}")


# =============================================================================
# DEMO 8 — Diamond problem: MRO ensures the shared ancestor runs once
# =============================================================================

class Diamond_A:
    def hello(self):
        print("  Diamond_A.hello")


class Diamond_B(Diamond_A):
    def hello(self):
        print("  Diamond_B.hello")
        super().hello()   # calls next in MRO, not necessarily A directly


class Diamond_C(Diamond_A):
    def hello(self):
        print("  Diamond_C.hello")
        super().hello()


class Diamond_D(Diamond_B, Diamond_C):
    pass


def demo_diamond():
    print("\n" + "=" * 60)
    print("DEMO 8 — Diamond problem")
    print("=" * 60)

    print("  Diamond_D MRO:", [c.__name__ for c in Diamond_D.__mro__])
    print()
    Diamond_D().hello()
    # B calls super → hits C (not A directly), then C calls super → hits A
    # A.hello runs exactly ONCE despite two inheritance paths


# =============================================================================
# DEMO 9 — SAP FI: BaseDocument hierarchy with super() throughout
# =============================================================================

class BaseDocument:
    COMPANY_CODE = "1000"

    def __init__(self, doc_number: str, posting_date: str):
        self.doc_number = doc_number
        self.posting_date = posting_date

    def validate(self) -> bool:
        return bool(self.doc_number) and bool(self.posting_date)

    def to_dict(self) -> dict:
        return {
            "doc_number": self.doc_number,
            "posting_date": self.posting_date,
            "company_code": BaseDocument.COMPANY_CODE,
        }

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.doc_number}, {self.posting_date})"


class InvoiceDocument(BaseDocument):
    def __init__(self, doc_number: str, posting_date: str, vendor_id: str, amount: float):
        super().__init__(doc_number, posting_date)
        self.vendor_id = vendor_id
        self.amount = amount

    def classify(self) -> str:
        return "HIGH_VALUE" if self.amount > 100_000 else "STANDARD"

    def to_dict(self) -> dict:
        d = super().to_dict()   # start with parent's fields
        d.update({"vendor_id": self.vendor_id, "amount": self.amount,
                  "classification": self.classify()})
        return d


class PaymentDocument(BaseDocument):
    def __init__(self, doc_number: str, posting_date: str, payment_method: str, amount: float):
        super().__init__(doc_number, posting_date)
        self.payment_method = payment_method
        self.amount = amount

    def to_dict(self) -> dict:
        d = super().to_dict()
        d.update({"payment_method": self.payment_method, "amount": self.amount})
        return d


class AuditMixin:
    """Adds audit-trail capability without touching document logic."""
    def log_change(self, field: str, old_val, new_val):
        print(f"  AUDIT: {self.doc_number} | {field}: {old_val!r} → {new_val!r}")


class AuditedInvoice(InvoiceDocument, AuditMixin):
    """Multiple inheritance: full invoice + audit trail."""
    pass


def demo_sap_fi_hierarchy():
    print("\n" + "=" * 60)
    print("DEMO 9 — SAP FI: BaseDocument hierarchy")
    print("=" * 60)

    inv = InvoiceDocument("1800123456", "2024-01-15", "V-1234", 250_000.00)
    pay = PaymentDocument("1500000001", "2024-01-15", "SEPA", 250_000.00)
    aud = AuditedInvoice("1800123457", "2024-01-15", "V-9999", 15_000.00)

    print(f"\n  {inv}")
    print(f"  validate: {inv.validate()}")     # inherited from BaseDocument
    print(f"  classify: {inv.classify()}")
    print(f"  to_dict:  {inv.to_dict()}")

    print(f"\n  {pay}")
    print(f"  validate: {pay.validate()}")     # same method, inherited

    print(f"\n  {aud}")
    print(f"  classify: {aud.classify()}")
    aud.log_change("vendor_id", "V-9999", "V-8888")

    print(f"\n  isinstance(inv, BaseDocument):    {isinstance(inv, BaseDocument)}")
    print(f"  isinstance(inv, InvoiceDocument): {isinstance(inv, InvoiceDocument)}")
    print(f"  isinstance(inv, PaymentDocument): {isinstance(inv, PaymentDocument)}")

    print(f"\n  AuditedInvoice MRO: {[c.__name__ for c in AuditedInvoice.__mro__]}")


# =============================================================================
# Entry point
# =============================================================================

if __name__ == "__main__":
    demo_basic_inheritance()
    demo_init_gotcha()
    demo_super_init()
    demo_super_method()
    demo_multilevel()
    demo_multiple_inheritance()
    demo_mro()
    demo_diamond()
    demo_sap_fi_hierarchy()
