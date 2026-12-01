#!/usr/bin/env python3
# Generator testov za nalogo mediane (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01–07   primer iz naloge in robni primeri
#   test08–10   N = 10^5
#   test11–16   skriti robni primeri (N = 1, N = 2, skrajne vrednosti, dvojniki)
#   test17–36   naraščajoča velikost, N od 10 do 10^5 (geometrijsko)
#   test37–50   N = 10^5 v različnih oblikah; padajoči vhodi so najslabši
#               primer za rešitev, ki vstavlja v urejen vektor (O(N^2))
#
# Pasti: pri sodem n je mediana spodnja od srednjih dveh; veliko enakih
# vrednosti (multiset z iteratorjem na mediano).
#
# Pričakovane izhode izračuna mediane_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z mediane_brute.py.
# Časovna omejitev v judgu je 1 s (make test T=1).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_N, MAX_X = 10**5, 10**9

def vhod(x):
    return [len(x)] + x

def naklj(n, mx=MAX_X):
    return lambda r: vhod([r.randint(0, mx) for _ in range(n)])

def narascajoce(n, mx=MAX_X):
    return lambda r: vhod(sorted(r.randint(0, mx) for _ in range(n)))

def padajoce(n, mx=MAX_X):
    return lambda r: vhod(sorted((r.randint(0, mx) for _ in range(n)), reverse=True))

def enake(n, x):
    return lambda r: vhod([x] * n)

def skrajne(n):
    """Le vrednosti 0 in 10^9."""
    return lambda r: vhod([r.choice([0, MAX_X]) for _ in range(n)])

def cik_cak(n):
    """Izmenično z obeh koncev proti sredini: 0, 10^9, 1, 10^9 - 1, …"""
    return lambda r: vhod([i // 2 if i % 2 == 0 else MAX_X - i // 2 for i in range(n)])

def od_sredine(n):
    """Od sredine navzven: vsaka nova vrednost je skrajna."""
    s = MAX_X // 2
    return lambda r: vhod([s - i // 2 if i % 2 == 0 else s + i // 2 + 1 for i in range(n)])

def mesano(n):
    """Naključna oblika za srednje teste."""
    def f(r):
        izbira = r.randrange(7)
        if izbira == 0: return naklj(n)(r)
        if izbira == 1: return naklj(n, r.choice([1, 5, 100]))(r)
        if izbira == 2: return narascajoce(n)(r)
        if izbira == 3: return padajoce(n, r.choice([10, MAX_X]))(r)
        if izbira == 4: return skrajne(n)(r)
        if izbira == 5: return cik_cak(n)(r)
        return od_sredine(n)(r)
    return f

javni = [
    ("primer iz naloge", iz_datoteke("primer.in")),
    ("N = 1", "1\n5\n"),
    ("N = 2, padajoče", "2\n7\n3\n"),
    ("vse enake", enake(10, 7)),
    ("naraščajoče", "10\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n"),
    ("padajoče", "10\n10\n9\n8\n7\n6\n5\n4\n3\n2\n1\n"),
    ("skrajne vrednosti", "9\n1000000000\n0\n1000000000\n0\n0\n1000000000\n1000000000\n0\n1000000000\n"),
    ("N = 10^5, naključno", naklj(MAX_N)),
    ("N = 10^5, padajoče", padajoce(MAX_N)),
    ("N = 10^5, malo različnih vrednosti", naklj(MAX_N, 3)),
]

skriti = [
    ("N = 2, naraščajoče", "2\n3\n5\n"),
    ("N = 1, najmanjša vrednost", "1\n0\n"),
    ("N = 1, največja vrednost", "1\n1000000000\n"),
    ("N = 10, z obeh koncev proti sredini", cik_cak(10)),
    ("N = 10, dve različni vrednosti", naklj(10, 1)),
    ("N = 20, od sredine navzven", od_sredine(20)),
]
for j in range(20):                                    # geometrijsko N od 10 do 10^5
    n = round(10 * 10**4 ** (j / 19))
    skriti.append((f"N = {n}", mesano(n)))
skriti += [
    ("N = 10^5, vse enake", enake(MAX_N, MAX_X)),
    ("N = 10^5, naraščajoče", narascajoce(MAX_N)),
    ("N = 10^5, padajoče z dvojniki", padajoce(MAX_N, 1000)),
    ("N = 10^5, le dve skrajni vrednosti", skrajne(MAX_N)),
    ("N = 10^5, z obeh koncev proti sredini", cik_cak(MAX_N)),
    ("N = 10^5, od sredine navzven", od_sredine(MAX_N)),
    ("N = 10^5, vrednosti do 1", naklj(MAX_N, 1)),
    ("N = 10^5, vrednosti do 100", naklj(MAX_N, 100)),
    ("N = 10^5, naključno", naklj(MAX_N)),
    ("N = 10^5, naključno", naklj(MAX_N)),
    ("N = 10^5, padajoče", padajoce(MAX_N)),
    ("N = 10^5, padajoče, različne", lambda r: vhod(list(range(MAX_X, MAX_X - MAX_N, -1)))),
    ("N = 10^5, naključno", naklj(MAX_N)),
    ("N = 10^5, padajoče", padajoce(MAX_N)),
]
assert len(javni) == 10 and len(skriti) == 40

def veljaven(v):
    N, *x = map(int, v.split())
    assert 1 <= N <= MAX_N and len(x) == N, "N"
    assert len(v.split("\n")) == N + 2, "ena meritev v vrstici"
    assert all(0 <= a <= MAX_X for a in x), "x"

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 8), *range(11, 35)]

generiraj(testi, resitev="mediane_ai.cpp", veljaven=veljaven,
          preveri=[("mediane_brute.py", BRUTE)])
