#!/usr/bin/env python3
# Generator testov za nalogo vreča (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01      primer iz naloge
#   test02–07   robni primeri (brez poizvedb, odstranjevanje manjkajočih,
#               ponovitve, s < x in s > x, meji 1 in 10^6, prelivanje)
#   test08–10   veliki, N = 10^6
#   test11–50   skriti: robni, naraščajoča velikost (geometrijsko), veliki
#
# Pasti: odstranjevanje števila, ki ga ni (ne sme iti v minus); odstrani se
# le en izmed enakih; meje intervala so vključene, a = min(s, x), b = max(s, x)
# (tudi s > x); vsota odgovorov do ~2,5·10^11 → long long; poizvedba, ki
# pregleda vse elemente vreče ali vse vrednosti intervala, je prepočasna.
#
# Pričakovane izhode izračuna vreca_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z vreca_brute.py.
# Časovna omejitev v judgu je 1 s (make test T=1).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_N = 10**6
MAX_X = 10**6

def vhod(ops):
    return [len(ops)] + [f"{s} {x}" for s, x in ops]

def dodaj(r, x):
    """s < 0: večinoma kratek (manjši testi), včasih poljuben."""
    return (-r.randint(1, 9) if r.random() < 0.9 else -r.randint(1, MAX_X), x)

def odstrani(x):
    return (0, x)

def poizvedba(r, a, b):
    """Poizvedba [a, b]; naključno, ali je s spodnja ali zgornja meja."""
    return (a, b) if r.random() < 0.5 else (b, a)

def nakljucni(n, vrednosti=MAX_X, utezi=(4, 2, 3), sirina=None, enake_vrednosti=None):
    """n naključnih operacij z utežmi (dodaj, odstrani, poizvedba).
    vrednosti: x iz [1, vrednosti]; sirina: največja širina intervala (None = poljubna);
    odstranjevanje večinoma izbere prisoten element (sicer naključen)."""
    def f(r):
        ops, vreca = [], []
        for _ in range(n):
            vrsta = r.choices((0, 1, 2), utezi)[0]
            if vrsta == 0:
                x = r.randint(1, vrednosti)
                ops.append(dodaj(r, x))
                vreca.append(x)
            elif vrsta == 1:
                if vreca and r.random() < 0.8:
                    i = r.randrange(len(vreca))
                    vreca[i], vreca[-1] = vreca[-1], vreca[i]
                    ops.append(odstrani(vreca.pop()))
                else:
                    ops.append(odstrani(r.randint(1, vrednosti)))
            else:
                if sirina is None:
                    a, b = sorted((r.randint(1, vrednosti), r.randint(1, vrednosti)))
                else:
                    a = r.randint(1, vrednosti)
                    b = min(vrednosti, a + r.randint(0, sirina))
                ops.append(poizvedba(r, a, b))
        return vhod(ops)
    return f

def najprej_dodaj(n, poizvedbe_cel_interval=True, vrednosti=MAX_X):
    """Pol dodajanj, nato pol poizvedb (cel interval → vsota ~ n^2/4, prelivanje)."""
    def f(r):
        k = n // 2
        ops = [dodaj(r, r.randint(1, vrednosti)) for _ in range(k)]
        for _ in range(n - k):
            if poizvedbe_cel_interval:
                ops.append(poizvedba(r, 1, r.choice([vrednosti, MAX_X])))
            else:
                a, b = sorted((r.randint(1, MAX_X), r.randint(1, MAX_X)))
                ops.append(poizvedba(r, a, b))
        return vhod(ops)
    return f

def vse_enako(n, x):
    """Dodajanja in odstranjevanja istega x, vmes poizvedbe, ki ga (ne) zajamejo."""
    def f(r):
        ops = []
        for _ in range(n):
            vrsta = r.randrange(3)
            if vrsta == 0: ops.append(dodaj(r, x))
            elif vrsta == 1: ops.append(odstrani(x))
            else:
                a = r.choice([x, max(1, x - 1), 1])
                b = r.choice([x, min(MAX_X, x + 1), MAX_X])
                ops.append(poizvedba(r, a, b))
        return vhod(ops)
    return f

def odstranjevanje_praznih(n):
    """Veliko odstranjevanj elementov, ki jih ni (vreča ne sme iti v minus)."""
    def f(r):
        ops = []
        for i in range(n):
            if i % 3 == 0: ops.append(odstrani(r.randint(1, 10)))
            elif i % 3 == 1: ops.append(dodaj(r, r.randint(1, 10)) if r.random() < 0.3 else odstrani(r.randint(1, 10)))
            else: ops.append(poizvedba(r, *sorted((r.randint(1, 10), r.randint(1, 10)))))
        return vhod(ops)
    return f

def meje(n):
    """Vrednosti 1 in 10^6 ter poizvedbe z mejami tik ob njih."""
    def f(r):
        ops = []
        for _ in range(n):
            vrsta = r.randrange(4)
            x = r.choice([1, 2, MAX_X - 1, MAX_X])
            if vrsta == 0: ops.append(dodaj(r, x))
            elif vrsta == 1: ops.append(odstrani(x))
            else:
                a, b = sorted((r.choice([1, 2, MAX_X - 1, MAX_X]), r.choice([1, 2, MAX_X - 1, MAX_X])))
                ops.append(poizvedba(r, a, b))
        return vhod(ops)
    return f

def mesano(n):
    """Naključna oblika za srednje teste."""
    def f(r):
        izbira = r.randrange(5)
        vrednosti = r.choice([10, 1000, MAX_X])
        if izbira == 0: return nakljucni(n, vrednosti)(r)
        if izbira == 1: return nakljucni(n, vrednosti, (1, 1, 1), sirina=10)(r)
        if izbira == 2: return nakljucni(n, vrednosti, (2, 3, 2))(r)
        if izbira == 3: return najprej_dodaj(n, r.random() < 0.5, vrednosti)(r)
        return meje(n)(r)
    return f

javni = [
    ("primer iz naloge", iz_datoteke("primer.in")),
    ("N = 1, le dodajanje (brez poizvedb)", "1\n-5 3\n"),
    ("N = 1, poizvedba na prazni vreči", "1\n7 2\n"),
    ("odstranjevanje manjkajočih in ponovitve", "9\n0 4\n-1 4\n-2 4\n0 4\n0 4\n0 4\n4 4\n-1 4\n4 4\n"),
    ("eno samo število, s < x in s > x", vse_enako(50, 7)),
    ("vrednosti 1 in 10^6, meje intervalov", meje(200)),
    ("N = 1000, vrednosti do 10", nakljucni(1000, 10)),
    ("N = 10^6, vrednosti do 100", nakljucni(MAX_N, 100)),
    ("N = 10^6, 5·10^5 dodajanj, nato poizvedbe čez vse", najprej_dodaj(MAX_N, True, 10)),
    ("N = 10^6, vrednosti do 1000, ozki intervali", nakljucni(MAX_N, 1000, sirina=5)),
]

skriti = [
    ("N = 1, odstranjevanje iz prazne vreče", "1\n0 1\n"),
    ("N = 2, poizvedba z a = b", "2\n-3 1000000\n1000000 1000000\n"),
    ("N = 3, poizvedba s s > x", "3\n-1 5\n-1 6\n9 5\n"),
    ("veliko odstranjevanj manjkajočih", odstranjevanje_praznih(300)),
    ("eno samo število 10^6", vse_enako(500, MAX_X)),
    ("eno samo število 1", vse_enako(500, 1)),
]
for j in range(24):                                    # geometrijsko N od 10 do 10^6
    n = round(10 * 10**5 ** (j / 23))
    skriti.append((f"N = {n}", mesano(n)))
skriti += [
    ("N = 10^6, vrednosti do 10", nakljucni(MAX_N, 10)),
    ("N = 10^6, veliko odstranjevanj", nakljucni(MAX_N, MAX_X, (2, 3, 2))),
    ("N = 10^6, 5·10^5 dodajanj, nato naključne poizvedbe", najprej_dodaj(MAX_N, False)),
    ("N = 10^6, vrednosti 1 in 10^6", meje(MAX_N)),
    ("N = 10^6, eno samo število", vse_enako(MAX_N, 500000)),
    ("N = 10^6, večinoma poizvedbe", nakljucni(MAX_N, MAX_X, (1, 0, 4))),
    ("N = 10^6, večinoma dodajanja", nakljucni(MAX_N, MAX_X, (4, 0, 1))),
    ("N = 10^6, ozki intervali", nakljucni(MAX_N, MAX_X, sirina=100)),
    ("N = 10^6, vse vrednosti 1, poizvedbe [1, 10^6]", najprej_dodaj(MAX_N, True, 1)),
    ("N = 10^6, naključno", nakljucni(MAX_N)),
]
assert len(javni) == 10 and len(skriti) == 40

def veljaven(v):
    vrstice = v.split("\n")
    assert vrstice[-1] == "", "\\n na koncu"
    n = int(vrstice[0])
    assert 1 <= n <= MAX_N and len(vrstice) == n + 2, "N"
    for vr in vrstice[1:-1]:
        s, x = map(int, vr.split())
        assert 1 <= x <= MAX_X, "x"
        assert abs(s) <= MAX_X, "s"

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 8), *range(11, 35), 38, 42, 45]

generiraj(testi, resitev="vreca_ai.cpp", veljaven=veljaven,
          preveri=[("vreca_brute.py", BRUTE)])
