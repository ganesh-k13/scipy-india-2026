"""Benchmark behind slide 26: np.bitwise_count vs the real alternatives.

Task: total Hamming distance between two packed bit-vectors — the
`np.bitwise_count(a ^ b).sum()` idiom from slide 3.

Every method is asserted to return the identical distance before it is
timed; an unverified popcount benchmark measures nothing.

    python -m venv /tmp/benchvenv
    /tmp/benchvenv/bin/pip install 'numpy==2.5.1' gmpy2 bitarray
    /tmp/benchvenv/bin/python -I bench/hamming_popcount.py

gmpy2 and bitarray are optional; their rows are skipped if absent.
"""
import time

import numpy as np

try:
    import gmpy2
except ImportError:
    gmpy2 = None
try:
    import bitarray
except ImportError:
    bitarray = None

LUT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)
M1 = np.uint64(0x5555555555555555)
M2 = np.uint64(0x3333333333333333)
M4 = np.uint64(0x0F0F0F0F0F0F0F0F)
H01 = np.uint64(0x0101010101010101)


def _best(fn, reps):
    fn()  # warm up
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return min(ts)


def bench(nbytes, reps=15):
    rng = np.random.default_rng(0)
    n64 = nbytes // 8
    a = rng.integers(0, 2**64, size=n64, dtype=np.uint64)
    b = rng.integers(0, 2**64, size=n64, dtype=np.uint64)

    # Pre-converted native forms: these rows assume the data already lives
    # in that representation. Converting from NumPy is measured separately.
    a_bytes, b_bytes = a.tobytes(), b.tobytes()
    a_int = int.from_bytes(a_bytes, "little")
    b_int = int.from_bytes(b_bytes, "little")
    a_list, b_list = a.tolist(), b.tolist()

    def swar():
        x = a ^ b
        x = x - ((x >> np.uint64(1)) & M1)
        x = (x & M2) + ((x >> np.uint64(2)) & M2)
        x = (x + (x >> np.uint64(4))) & M4
        return int(((x * H01) >> np.uint64(56)).sum())

    methods = [
        ("np.bitwise_count(a ^ b).sum()", lambda: int(np.bitwise_count(a ^ b).sum())),
        ("np.unpackbits(...).sum()",
         lambda: int(np.unpackbits((a ^ b).view(np.uint8)).sum())),
        ("256-entry LUT, fancy index",
         lambda: int(LUT[(a ^ b).view(np.uint8)].sum())),
        ("SWAR in NumPy array ops", swar),
        ("int.bit_count() on a bigint", lambda: (a_int ^ b_int).bit_count()),
        ("Python loop over int.bit_count()",
         lambda: sum((x ^ y).bit_count() for x, y in zip(a_list, b_list))),
        ("bigint, INCLUDING numpy->int",
         lambda: (int.from_bytes(a.tobytes(), "little")
                  ^ int.from_bytes(b.tobytes(), "little")).bit_count()),
    ]
    if gmpy2 is not None:
        a_m, b_m = gmpy2.mpz(a_int), gmpy2.mpz(b_int)
        methods.append(("gmpy2.popcount", lambda: gmpy2.popcount(a_m ^ b_m)))
    if bitarray is not None:
        a_ba, b_ba = bitarray.bitarray(), bitarray.bitarray()
        a_ba.frombytes(a_bytes)
        b_ba.frombytes(b_bytes)
        methods.append(("bitarray .count()", lambda: (a_ba ^ b_ba).count()))

    expect = methods[0][1]()
    rows = []
    for name, fn in methods:
        got = fn()
        assert got == expect, f"{name} returned {got}, expected {expect}"
        rows.append((name, _best(fn, 3 if "loop" in name else reps)))
    return rows, expect


if __name__ == "__main__":
    for mb in (1, 8, 32):
        rows, expect = bench(mb << 20)
        base = dict(rows)["np.bitwise_count(a ^ b).sum()"]
        print(f"\n=== {mb} MB per operand — distance {expect:,} ===")
        for name, t in sorted(rows, key=lambda r: r[1]):
            print(f"  {name:<34} {t * 1e3:>9.2f} ms  {t / base:>7.2f}x")
