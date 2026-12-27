"""
Chapter 01 — Multithreading in Python
Demonstrates: class threads, function threads, join(), I/O-bound vs CPU-bound, GIL, multiprocessing.

Run each section independently by commenting/uncommenting the if __name__ == '__main__' blocks,
or run the full file to see all demonstrations sequentially.
"""

from threading import Thread
from time import sleep, time
from multiprocessing import Process


# ─────────────────────────────────────────────────────────────────
# SECTION 1: Class-based threads (readable but not preferred)
# Inherit Thread and override run() — start() internally calls run()
# ─────────────────────────────────────────────────────────────────

class Hello(Thread):
    def run(self):
        # run() is the contract Thread expects — start() calls this in a new thread
        for i in range(5):
            print("Hello", i + 1)
            sleep(0.3)


class Hi(Thread):
    def run(self):
        for i in range(5):
            print("Hi", i + 1)
            sleep(0.3)


# ─────────────────────────────────────────────────────────────────
# SECTION 2: Function-based threads (Pythonic — preferred approach)
# No class needed; pass the function as target=
# ─────────────────────────────────────────────────────────────────

def hello():
    for i in range(5):
        print("Hello", i + 1)
        sleep(0.3)


def hi():
    for i in range(5):
        print("Hi", i + 1)
        sleep(0.3)


# ─────────────────────────────────────────────────────────────────
# SECTION 3: I/O-bound simulation — file download
# sleep() simulates network latency (the CPU is idle during sleep)
# ─────────────────────────────────────────────────────────────────

def download(file_name):
    print("Downloading...", file_name)
    sleep(0.5)                          # simulates 0.5 seconds of network wait
    print("Download complete:", file_name)


# ─────────────────────────────────────────────────────────────────
# SECTION 4: CPU-bound computation
# Sum of squares — CPU is busy the entire time, no I/O wait
# Equivalent to recalculating FAGLFLEXT totals for a large period
# ─────────────────────────────────────────────────────────────────

def calculate(n1, n2):
    total = 0
    for n in range(n1, n2):
        total += n * n                  # CPU is active on every iteration


# ─────────────────────────────────────────────────────────────────
# MAIN — runs all demonstrations in order
# ─────────────────────────────────────────────────────────────────

if __name__ == '__main__':

    # ── Demo 1: class-based threads ────────────────────────────
    print("\n=== Demo 1: Class-based threads ===")
    t1 = Hello()
    t2 = Hi()
    t1.start()
    t2.start()
    t1.join()                           # wait for Hello thread to finish
    t2.join()                           # wait for Hi thread to finish
    print("Demo 1 complete\n")

    # ── Demo 2: function-based threads ─────────────────────────
    print("=== Demo 2: Function-based threads (Pythonic) ===")
    t1 = Thread(target=hello)
    t2 = Thread(target=hi)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print("Demo 2 complete\n")

    # ── Demo 3: join() shows "Bye" comes last ──────────────────
    print("=== Demo 3: join() ensures Bye prints last ===")
    t1 = Thread(target=hello)
    t2 = Thread(target=hi)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    print("Bye")                        # guaranteed after both threads finish
    print()

    # ── Demo 4: I/O-bound — serial vs threaded download ────────
    print("=== Demo 4: I/O-bound — serial vs threaded download ===")

    files = ['invoice_batch.csv', 'vendor_master.xlsx', 'gl_postings.pdf']

    # serial: 3 × 0.5 seconds = 1.5 seconds
    start = time()
    for f in files:
        download(f)
    serial_time = time() - start
    print(f"Serial time: {serial_time:.2f} seconds\n")

    # threaded: all three downloads overlap → ≈ 0.5 seconds
    threads = []
    for f in files:
        t = Thread(target=download, args=(f,))  # args must be a tuple; trailing comma for single values
        threads.append(t)

    start = time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    threaded_time = time() - start
    print(f"Threaded time: {threaded_time:.2f} seconds")
    print(f"Speed-up: {serial_time / threaded_time:.1f}×\n")

    # ── Demo 5: CPU-bound — serial vs threaded vs multiprocess ─
    print("=== Demo 5: CPU-bound — GIL prevents thread speed-up ===")

    num = 10_000_000                    # reduced from 50M for fast demo; increase to see the gap clearly
    mid = num // 2

    # serial
    start = time()
    calculate(0, num)
    serial_time = time() - start
    print(f"Serial: {serial_time:.2f} seconds")

    # threaded — GIL means only one thread runs Python at a time
    t1 = Thread(target=calculate, args=(0, mid))
    t2 = Thread(target=calculate, args=(mid, num))
    start = time()
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    threaded_time = time() - start
    print(f"Threaded (GIL applies): {threaded_time:.2f} seconds")

    # multiprocessing — each process has its own GIL; true parallelism
    p1 = Process(target=calculate, args=(0, mid))
    p2 = Process(target=calculate, args=(mid, num))
    start = time()
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    multiproc_time = time() - start
    print(f"Multiprocessing (no GIL): {multiproc_time:.2f} seconds")
    print(f"\nConclusion: for CPU-bound work, multiprocessing is {threaded_time / multiproc_time:.1f}× faster than threading")
    print("Bye")
