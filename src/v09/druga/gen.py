#!/usr/bin/env python3
# Generator testov za nalogo druga (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01      primer iz naloge
#   test02–07   robni primeri (drugi primer iz naloge, N = 2, drevo, nepovezan,
#               enako dolgi najkrajši poti, cikli, ki visijo s edine poti)
#   test08–10   veliki, N = 2000, M = 10^4
#   test11–50   skriti: robni, naraščajoča velikost (geometrijsko), veliki
#
# Vsi grafi so enostavni (brez zank in vzporednih povezav). Vozlišča (razen 0
# in N-1) so naključno preštevilčena, povezave premešane.
# Pasti: druga najkrajša *sprehajalna* pot (Dijkstra z dvema razdaljama) ni
# enostavna – cikli in viseča vozlišča ob edini poti (odgovor -1); več enako
# dolgih najkrajših poti (odgovor = najkrajša); mostovi na najkrajši poti;
# dolga najkrajša pot (~2000 povezav) – brisanje vsake povezave posebej.
#
# Pričakovane izhode izračuna druga_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z druga_brute.py.
# Časovna omejitev v judgu je 11 s (make test T=11).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_N, MAX_M, MAX_W = 2000, 10**4, 10**4

def izpis(r, n, robovi):
    """robovi: (a, b, w) z izvorom 0 in ciljem n-1; preštevilči notranja vozlišča, premeša."""
    notranja = list(range(1, n - 1))
    r.shuffle(notranja)
    oznaka = [0] + notranja + [n - 1] if n >= 2 else [0]
    vrstice = []
    for a, b, w in robovi:
        a, b = oznaka[a], oznaka[b]
        if r.random() < 0.5:
            a, b = b, a
        vrstice.append((a, b, w))
    r.shuffle(vrstice)
    return [(n, len(vrstice))] + vrstice

def dodaj_nakljucne(r, n, robovi, m, wlo, whi, dovoljeno=None):
    """Doda naključne nove povezave (brez vzporednih), dokler jih ni m."""
    m = min(m, n * (n - 1) // 2)
    obstojece = {(min(a, b), max(a, b)) for a, b, _ in robovi}
    if dovoljeno is None and m - len(obstojece) > n * (n - 1) // 4:          # gost graf: izberi iz vseh parov
        vsi = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in obstojece]
        r.shuffle(vsi)
        for a, b in vsi[:m - len(robovi)]:
            robovi.append((a, b, r.randint(wlo, whi)))
        return robovi
    while len(robovi) < m:
        a, b = r.randrange(n), r.randrange(n)
        if dovoljeno:
            a, b = dovoljeno(r)
        if a == b or (min(a, b), max(a, b)) in obstojece:
            continue
        obstojece.add((min(a, b), max(a, b)))
        robovi.append((a, b, r.randint(wlo, whi)))
    return robovi

def nakljucen(n, m, whi=MAX_W, wlo=1):
    """Naključno vpeto drevo + naključne dodatne povezave."""
    def f(r):
        robovi = [(i, r.randrange(i), r.randint(wlo, whi)) for i in range(1, n)]
        return izpis(r, n, dodaj_nakljucne(r, n, robovi, m, wlo, whi))
    return f

def veriga(n, m, w_veriga=(1, 1), w_dodatne=(MAX_W, MAX_W)):
    """Veriga 0-1-…-(n-1) + dodatne povezave; z lahko verigo je najkrajša pot dolga n-1."""
    def f(r):
        robovi = [(i, i + 1, r.randint(*w_veriga)) for i in range(n - 1)]
        return izpis(r, n, dodaj_nakljucne(r, n, robovi, m, *w_dodatne))
    return f

def drevo(n, whi=MAX_W):
    """Drevo: natanko ena pot (odgovor -1)."""
    def f(r):
        return izpis(r, n, [(i, r.randrange(max(0, i - 5), i), r.randint(1, whi)) for i in range(1, n)])
    return f

def nepovezan(n, m, whi=MAX_W):
    """Dve komponenti: 0 v eni, n-1 v drugi (vsaka sama zase gosta)."""
    def f(r):
        k = n // 2
        A, B = list(range(0, k)), list(range(k, n))
        robovi = [(A[i], A[r.randrange(i)], r.randint(1, whi)) for i in range(1, len(A))]
        robovi += [(B[i], B[r.randrange(i)], r.randint(1, whi)) for i in range(1, len(B))]
        meja = min(m, len(A) * (len(A) - 1) // 2 + len(B) * (len(B) - 1) // 2)
        def par(r):
            X = A if r.random() < 0.5 else B
            return r.choice(X), r.choice(X)
        return izpis(r, n, dodaj_nakljucne(r, n, robovi, meja, 1, whi, dovoljeno=par))
    return f

def visece(n, cikli=True, obvoz=False, whi=MAX_W):
    """Edina pot 0-…-t; ob njej visijo cikli (trikotniki) in viseča vozlišča z lahkimi
    povezavami. Sprehod lahko gre tja in nazaj, enostavna pot ne. Neobvezen obvoz:
    ena alternativna pot z 11 povezavami dolžine 10^4 (edina druga enostavna pot)."""
    def f(r):
        dolzina = max(2, n // 3)
        robovi = [(i, i + 1, r.randint(1, whi)) for i in range(dolzina - 1)]
        pot = list(range(dolzina))
        nov = dolzina
        if obvoz:
            k = min(10, n - dolzina - 1)
            prej = 0
            for j in range(k):
                robovi.append((prej, nov, MAX_W))
                prej, nov = nov, nov + 1
            robovi.append((prej, dolzina - 1, MAX_W))
        while nov < n:
            v = r.choice(pot)
            if cikli and nov + 1 < n and r.random() < 0.5:   # trikotnik v-nov-nov+1
                robovi += [(v, nov, 1), (nov, nov + 1, 1), (nov + 1, v, 1)]
                nov += 2
            else:
                robovi.append((v, nov, 1))
                nov += 1
        # cilj mora biti n-1: zamenjaj oznaki dolzina-1 in n-1
        t = dolzina - 1
        zamenjaj = lambda x: n - 1 if x == t else (t if x == n - 1 else x)
        return izpis(r, n, [(zamenjaj(a), zamenjaj(b), w) for a, b, w in robovi])
    return f

def mreza(h, w, whi=1):
    """Mreža h × w, izvor in cilj v nasprotnih kotih (z whi = 1 ogromno enako dolgih poti)."""
    def f(r):
        n = h * w
        ind = lambda i, j: i * w + j
        robovi = []
        for i in range(h):
            for j in range(w):
                if i + 1 < h: robovi.append((ind(i, j), ind(i + 1, j), r.randint(1, whi)))
                if j + 1 < w: robovi.append((ind(i, j), ind(i, j + 1), r.randint(1, whi)))
        return izpis(r, n, robovi)
    return f

def lestev(k, whi=MAX_W):
    """Dve verigi dolžine k s prečkami; izvor na začetku ene, cilj na koncu druge."""
    def f(r):
        n = 2 * k
        A = list(range(0, k))
        B = list(range(k, 2 * k))          # B[-1] = n-1
        robovi = [(A[i], A[i + 1], r.randint(1, whi)) for i in range(k - 1)]
        robovi += [(B[i], B[i + 1], r.randint(1, whi)) for i in range(k - 1)]
        robovi += [(A[i], B[i], r.randint(1, whi)) for i in range(k)]
        return izpis(r, n, robovi)
    return f

def mostovi(bloki, velikost, m, whi=MAX_W):
    """Zaporedje gostih blokov, povezanih z mostovi (vsaka enostavna pot gre čez vse)."""
    def f(r):
        n = bloki * velikost
        robovi = []
        for b in range(bloki):
            o = b * velikost
            robovi += [(o + i, o + r.randrange(i), r.randint(1, whi)) for i in range(1, velikost)]
            if b:
                robovi.append((o - 1, o, r.randint(1, whi)))
        obstojece = {(min(a, b), max(a, b)) for a, b, _ in robovi}
        meja = min(m, bloki * velikost * (velikost - 1) // 2 + bloki - 1)
        while len(robovi) < meja:
            o = r.randrange(bloki) * velikost
            a, b = o + r.randrange(velikost), o + r.randrange(velikost)
            if a != b and (min(a, b), max(a, b)) not in obstojece:
                obstojece.add((min(a, b), max(a, b)))
                robovi.append((a, b, r.randint(1, whi)))
        return izpis(r, n, robovi)
    return f

def polni(n, whi=MAX_W):
    def f(r):
        return izpis(r, n, [(a, b, r.randint(1, whi)) for a in range(n) for b in range(a + 1, n)])
    return f

def enaki_poti(n, m, k=20):
    """Dve disjunktni enako dolgi kratki poti (k vmesnih vozlišč) + težke naključne
    povezave, ki ne skrajšajo poti (odgovor = najkrajša)."""
    def f(r):
        A = list(range(1, 1 + k))
        B = list(range(1 + k, 1 + 2 * k))
        t = n - 1
        dA = [r.randint(1, 100) for _ in range(k + 1)]
        dB = dA[:]
        r.shuffle(dB)
        robovi = [(x, y, w) for x, y, w in zip([0] + A, A + [t], dA)]
        robovi += [(x, y, w) for x, y, w in zip([0] + B, B + [t], dB)]
        return izpis(r, n, dodaj_nakljucne(r, n, robovi, m, 5000, MAX_W))
    return f

PRIMER2 = "7 7\n0 1 1\n0 2 1\n1 5 1\n2 3 1\n0 5 1\n4 2 1\n3 6 1\n"

javni = [
    ("primer iz naloge", iz_datoteke("primer.in")),
    ("drugi primer iz naloge", PRIMER2),
    ("N = 2, ena povezava", "2 1\n0 1 7\n"),
    ("trikotnik", "3 3\n0 1 2\n1 2 3\n0 2 5\n"),
    ("N = 300, nepovezan", nepovezan(300, 2000)),
    ("N = 200, ena pot, cikli ob njej", visece(200)),
    ("mreža 10 × 10, vse dolžine 1", mreza(10, 10)),
    ("N = 2000, M = 10^4, naključno", nakljucen(MAX_N, MAX_M)),
    ("N = 2000, M = 10^4, dolga najkrajša pot", veriga(MAX_N, MAX_M)),
    ("N = 2000, M = 10^4, dolga pot, naključne dolžine", veriga(MAX_N, MAX_M, (1, 100), (1000, MAX_W))),
]

skriti = [
    ("N = 2, ena povezava, največja dolžina", "2 1\n1 0 10000\n"),
    ("N = 3, pot", "3 2\n0 1 4\n2 1 4\n"),
    ("N = 4, povezava 0–(N-1) in ovinek", "4 4\n0 3 10\n0 1 1\n1 2 1\n2 3 1\n"),
    ("N = 4, nepovezan", "4 2\n0 1 1\n2 3 1\n"),
    ("N = 4, izoliran cilj", "4 3\n0 1 1\n1 2 1\n2 0 1\n"),
    ("drevo, N = 2000", drevo(MAX_N)),
    ("ena pot z visečimi vozlišči, N = 2000", visece(MAX_N, cikli=False)),
    ("ena pot s cikli ob njej, N = 2000", visece(MAX_N)),
    ("ena pot s cikli in dolg obvoz, N = 2000", visece(MAX_N, obvoz=True)),
    ("nepovezan, N = 2000, M = 10^4", nepovezan(MAX_N, MAX_M)),
    ("dve enako dolgi najkrajši poti, N = 2000", enaki_poti(MAX_N, MAX_M)),
    ("mostovi med bloki, N = 2000", mostovi(20, 100, MAX_M)),
    ("mostovi med bloki, N = 1000, kratki", mostovi(200, 5, MAX_M, whi=10)),
    ("lestev, N = 2000", lestev(1000)),
    ("lestev, N = 2000, dolžine 1", lestev(1000, 1)),
    ("polni graf, N = 141", polni(141)),
    ("mreža 40 × 50, vse dolžine 1", mreza(40, 50)),
    ("mreža 40 × 50, naključne dolžine", mreza(40, 50, MAX_W)),
    ("mreža 2 × 1000, dolžine do 3", mreza(2, 1000, 3)),
]
for j in range(14):                                    # geometrijsko N od 5 do 2000
    n = round(5 * 400 ** (j / 13))
    m = min(MAX_M, n * (n - 1) // 2, max(n, round(n * 5)))
    whi = [10, MAX_W][j % 2]
    skriti.append((f"N = {n}, M = {m}, naključno", nakljucen(n, m, whi)))
skriti += [
    ("N = 2000, M = 10^4, dolžine 1", nakljucen(MAX_N, MAX_M, 1)),
    ("N = 2000, M = 10^4, dolžine do 3", nakljucen(MAX_N, MAX_M, 3)),
    ("N = 2000, M = 2500, redek", nakljucen(MAX_N, 2500)),
    ("N = 2000, M = 10^4, veriga + naključne, vse dolžine 10^4", veriga(MAX_N, MAX_M, (MAX_W, MAX_W), (MAX_W, MAX_W))),
    ("N = 2000, M = 10^4, veriga z lahkimi bližnjicami", veriga(MAX_N, MAX_M, (1, 1), (2, 2))),
    ("N = 2000, M = 10^4, dolga pot, naključne dolžine", veriga(MAX_N, MAX_M, (1, 10), (1, MAX_W))),
    ("N = 2000, M = 10^4, dolga pot, težke dodatne", veriga(MAX_N, MAX_M)),
]
assert len(javni) == 10 and len(skriti) == 40, (len(javni), len(skriti))

def veljaven(v):
    t = list(map(int, v.split()))
    n, m = t[0], t[1]
    assert 1 <= n <= MAX_N and 1 <= m <= MAX_M, "N, M"
    assert len(t) == 2 + 3 * m, "število povezav"
    pari = set()
    for i in range(m):
        a, b, c = t[2 + 3 * i: 5 + 3 * i]
        assert 0 <= a < n and 0 <= b < n and a != b, "vozlišča"
        assert 1 <= c <= MAX_W, "dolžina"
        assert (min(a, b), max(a, b)) not in pari, "vzporedna povezava"
        pari.add((min(a, b), max(a, b)))

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 5), 6, *range(11, 20), 30, 31, 32]   # vse enostavne poti

generiraj(testi, resitev="druga_ai.cpp", veljaven=veljaven,
          preveri=[("druga_brute.py", BRUTE)])
