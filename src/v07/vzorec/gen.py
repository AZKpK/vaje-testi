#!/usr/bin/env python3
# Generator testov za nalogo vzorec (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01      primer iz naloge
#   test02–07   robni primeri (S same zvezdice, S daljši od T, ? in * na robovih,
#               najkrajši konec, ujemanje šele pozno)
#   test08–10   veliki, 50 parov z |S|, |T| do 1000
#   test11–50   skriti: robni, naraščajoča velikost (geometrijsko), veliki
#
# Pasti: ujemanje mora biti neprazno (S = "*" → "0 0", ne prazen podniz);
# * na začetku pomeni začetek 0, * na koncu najkrajši konec (ne do konca T);
# prvi začetek ni nujno prva pojavitev prve črke; ponavljajoči se nizi
# (aaaa…, abab…) z zvezdicami – rekurzivno iskanje s sledenjem nazaj je
# eksponentno, O(|S|·|T|^2) na par pa prepočasen.
#
# Pričakovane izhode izračuna vzorec_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z vzorec_brute.py.
# Časovna omejitev v judgu je 1 s (make test T=1).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_PAROV = 50
MAX_L = 1000
ABC = "abcdefghijklmnopqrstuvwxyz_"

def vhod(pari):
    return [len(pari)] + [f"{s} {t}" for s, t in pari]

def niz(r, n, abc=ABC):
    return "".join(r.choices(abc, k=n))

def iz_t(r, t, p_vpr=0.2, p_zvezda=0.1, dolzina=None, robne_zvezde=0.3):
    """Vzorec iz podniza t: nekatere znake zamenja z ?, nekatere odseke z *
    (zato ujemanje obstaja); včasih doda * na začetek in/ali konec."""
    dolzina = dolzina or r.randint(1, len(t))
    z = r.randint(0, len(t) - dolzina)
    pod = t[z:z + dolzina]
    s, i = [], 0
    while i < len(pod):
        if r.random() < p_zvezda:
            s.append("*")
            i += r.randint(0, 5)
        else:
            s.append("?" if r.random() < p_vpr else pod[i])
            i += 1
    if r.random() < robne_zvezde: s.insert(0, "*")
    if r.random() < robne_zvezde: s.append("*")
    s = "".join(s)[:MAX_L] or "?"
    return s

def pokvari(r, s, abc=ABC):
    """Zamenja eno črko vzorca (ujemanje ponavadi izgine)."""
    crke = [i for i, c in enumerate(s) if c not in "?*"]
    if not crke:
        return s
    i = r.choice(crke)
    druge = [c for c in abc if c != s[i]] or [c for c in ABC if c != s[i]]
    return s[:i] + r.choice(druge) + s[i + 1:]

def nakljucen_vzorec(r, n, abc=ABC, p_vpr=0.2, p_zvezda=0.1):
    return "".join("*" if (x := r.random()) < p_zvezda else "?" if x < p_zvezda + p_vpr else r.choice(abc)
                   for _ in range(n))

def par(r, lt, abc=ABC, vrsta=None):
    """En par (S, T) dolžine T do lt; vrsta izbere način."""
    t = niz(r, lt, abc)
    vrsta = vrsta or r.choice(["iz_t", "iz_t", "pokvarjen", "nakljucen", "kratek"])
    if vrsta == "iz_t":
        s = iz_t(r, t)
    elif vrsta == "pokvarjen":
        s = pokvari(r, iz_t(r, t), abc)
    elif vrsta == "kratek":
        s = iz_t(r, t, dolzina=r.randint(1, min(len(t), 6)))
    else:
        s = nakljucen_vzorec(r, r.randint(1, lt), abc)
    return s, t

def pari(stevilo, lt, abc=ABC, vrsta=None):
    def f(r):
        return vhod([par(r, lt, r.choice([abc, "ab", "abc", "a_"]), vrsta) for _ in range(stevilo)])
    return f

def ponavljajoci(r):
    """Težki za sledenje nazaj: T iz enakih ali periodičnih znakov,
    vzorci z veliko * in ? ter brez ujemanja čisto na koncu."""
    out = []
    for _ in range(MAX_PAROV):
        izbira = r.randrange(5)
        if izbira == 0:                                   # *a*a*a…*b na aaaa…
            t = "a" * MAX_L
            s = ("*a" * 499) + "*b"
        elif izbira == 1:                                 # a?a?…c na abab…
            t = ("ab" * 500)
            s = "a?" * 450 + "c"
        elif izbira == 2:                                 # ????…?b na aaa…ab (konec)
            t = "a" * (MAX_L - 1) + "b"
            s = "?" * r.randint(500, 999) + "b"
        elif izbira == 3:                                 # *a*?*a*… na aaaa… z ujemanjem
            t = "a" * MAX_L
            s = "".join(r.choice(["*", "a", "?"]) for _ in range(MAX_L))
        else:                                             # dolg vzorec, ki se ujema le enkrat na koncu
            t = "_" * (MAX_L - 20) + niz(r, 20, "ab")
            s = "*" * 400 + "_" * 300 + "*" * 280 + t[-20:]
        out.append((s[:MAX_L], t))
    return vhod(out)

def veliki(lt=MAX_L, ls=None, abc=ABC):
    """50 parov z |T| = lt in dolgimi vzorci iz T (z * in ?) ali pokvarjenimi."""
    def f(r):
        out = []
        for i in range(MAX_PAROV):
            t = niz(r, lt, abc)
            s = iz_t(r, t, p_vpr=0.3, p_zvezda=0.05, dolzina=ls or r.randint(lt // 2, lt))
            if i % 2:
                s = pokvari(r, s, abc)
            out.append((s, t))
        return vhod(out)
    return f

javni = [
    ("primer iz naloge", iz_datoteke("primer.in")),
    ("vzorci iz samih zvezdic in vprašajev",
        "6\n* a\n** ab\n?* abc\n*? a_b\n??? ab\n*?*?* abc\n"),
    ("vzorec daljši od niza, |S| = |T|",
        "4\nabcd abc\nabc abc\nab?d abcd\nab?d abce\n"),
    ("* na začetku/koncu, najkrajši konec",
        "5\n*b xxbxxb\nb* xxbxxb\n*b* xxbxxb\na*b xaabab\n_*_ x_y_z_\n"),
    ("prvi začetek ni prva pojavitev prve črke",
        "3\nab?d xabxabcd\naa*c aaab_aac\nb?b abbbab\n"),
    ("kratki naključni pari, abeceda {a, b}", pari(MAX_PAROV, 15, "ab")),
    ("|T| = 100, mešano", pari(MAX_PAROV, 100)),
    ("50 parov, |T| = 1000, dolgi vzorci", veliki()),
    ("ponavljajoči se nizi (aaaa…, abab…)", ponavljajoci),
    ("50 parov, |T| = 1000, abeceda {a, b}", veliki(abc="ab")),
]

skriti = [
    ("|S| = |T| = 1", "4\na a\na b\n? z\n* _\n"),
    ("|S| = 1000 samih *, |T| = 1", "1\n" + "*" * MAX_L + " q\n"),
    ("|S| = 1000 ?, |T| = 999 in 1000", "2\n" + "?" * MAX_L + " " + "a" * 999 + "\n" + "?" * MAX_L + " " + "a" * MAX_L + "\n"),
    ("ujemanje le na koncu niza", lambda r: vhod([("x?z", "a" * 997 + "xyz"), ("*xyz", "a" * 997 + "xyz"), ("_*_", "a" * 998 + "__")])),
    ("ponavljajoči se nizi 2", ponavljajoci),
    ("brez ujemanja, kratki vzorci", pari(MAX_PAROV, 200, "abc", "pokvarjen")),
]
for j in range(24):                                    # geometrijsko |T| od 5 do 1000
    lt = round(5 * 200 ** (j / 23))
    skriti.append((f"|T| do {lt}", pari(MAX_PAROV, lt)))
skriti += [
    ("50 parov, |T| = 1000, |S| = 1000 (vprašaji in črke)", veliki(ls=MAX_L)),
    ("50 parov, |T| = 1000, kratki vzorci", pari(MAX_PAROV, MAX_L, ABC, "kratek")),
    ("50 parov, |T| = 1000, naključni vzorci", pari(MAX_PAROV, MAX_L, ABC, "nakljucen")),
    ("50 parov, |T| = 1000, abeceda {a, _}", veliki(abc="a_")),
    ("50 parov, |T| = 1000, |S| ≈ 500", veliki(ls=500)),
    ("50 parov, |T| = 1000, vzorci iz T", pari(MAX_PAROV, MAX_L, ABC, "iz_t")),
    ("50 parov, |T| = 1000, pokvarjeni vzorci", pari(MAX_PAROV, MAX_L, "ab", "pokvarjen")),
    ("ponavljajoči se nizi 3", ponavljajoci),
    ("50 parov, |T| = 1000, abeceda {a}", veliki(abc="a")),
    ("50 parov, |T| = 1000, |S| = 1000", veliki(ls=MAX_L, abc="ab")),
]
assert len(javni) == 10 and len(skriti) == 40

def veljaven(v):
    vrstice = v.split("\n")
    assert vrstice[-1] == "", "\\n na koncu"
    n = int(vrstice[0])
    assert 1 <= n <= MAX_PAROV and len(vrstice) == n + 2, "N"
    for vr in vrstice[1:-1]:
        s, t = vr.split(" ")
        assert 1 <= len(s) <= MAX_L and 1 <= len(t) <= MAX_L, "dolžine"
        assert set(s) <= set(ABC + "?*") and set(t) <= set(ABC), "znaki"

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 8), *range(11, 15), *range(17, 33), 42]

generiraj(testi, resitev="vzorec_ai.cpp", veljaven=veljaven,
          preveri=[("vzorec_brute.py", BRUTE)])
