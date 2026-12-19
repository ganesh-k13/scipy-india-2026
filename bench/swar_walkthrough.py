"""Verify the SWAR popcount walkthrough shown on the 'Watch it run' slide.

Constants are NumPy's own MAGIC16, from
numpy/_core/src/npymath/npy_math_internal.h.src:79. The slide shows 16 bits
so it fits; the 64-bit version is identical with wider masks and a 56-bit
final shift.

    python3 -I bench/swar_walkthrough.py
"""
MAGIC16 = (0x5555, 0x3333, 0x0F0F, 0x0101)
WIDTH = 16
MASK = (1 << WIDTH) - 1


def grouped(x, field):
    bits = format(x & MASK, f"0{WIDTH}b")
    return " ".join(bits[i:i + field] for i in range(0, WIDTH, field))


def field_values(x, field):
    bits = format(x & MASK, f"0{WIDTH}b")
    return [int(bits[i:i + field], 2) for i in range(0, WIDTH, field)]


def popcount_swar(a, trace=False):
    m0, m1, m2, m3 = MAGIC16
    if trace:
        print(f"a            {grouped(a, 4)}")
    a = (a - ((a >> 1) & m0)) & MASK
    if trace:
        print(f"1. pairs     {grouped(a, 2)}   {field_values(a, 2)}")
    a = ((a & m1) + ((a >> 2) & m1)) & MASK
    if trace:
        print(f"2. nibbles   {grouped(a, 4)}   {field_values(a, 4)}")
    a = ((a + (a >> 4)) & m2) & MASK
    if trace:
        print(f"3. bytes     {grouped(a, 8)}   {field_values(a, 8)}")
    prod = (a * m3) & MASK
    if trace:
        print(f"4. x0x0101   {grouped(prod, 8)}   >> 8 = {prod >> 8}")
    return prod >> 8


if __name__ == "__main__":
    slide = 0b1011001011110001
    print(f"MAGIC16 = {tuple(hex(m) for m in MAGIC16)}\n")
    got = popcount_swar(slide, trace=True)
    want = bin(slide).count("1")
    print(f"\nresult {got}, popcount {want}: {'OK' if got == want else 'FAIL'}")
    assert got == want

    # Exhaustive: the whole point of a bit trick is that it holds for every input.
    bad = [x for x in range(1 << WIDTH) if popcount_swar(x) != bin(x).count("1")]
    print(f"exhaustive over all {1 << WIDTH} 16-bit inputs: "
          f"{'all correct' if not bad else f'{len(bad)} FAILURES'}")
    assert not bad
