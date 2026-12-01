#!/usr/bin/env python3
# Generator testov za nalogo razporeditev (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01      primer 1 iz naloge (primer 2 je test02)
#   test02–07   robni primeri (primer 2, N = 2, liha kontura v zadnji komponenti,
#               požrešno barvanje 1..N odpove, osamljeni otroci)
#   test08–10   veliki
#   test11–50   skriti: robni, naraščajoča velikost (geometrijsko), veliki
#
# Pasti: leksikografsko najmanjša rešitev – v vsaki komponenti dobi najmanjši
# otrok skupino 1 (začetek iskanja pri poljubnem otroku je napačen); požrešno
# barvanje po vrsti 1..N brez širjenja po komponenti odpove; pri -1 se izpiše
# samo -1 (tudi če je liha kontura šele v zadnji komponenti); osamljeni otroci
# (skupina 1); dolge poti (globoka rekurzija); M do 10^6.
#
# Pričakovane izhode izračuna razporeditev_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z razporeditev_brute.py.
# Časovna omejitev v judgu je 1 s (make test T=1).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_N = 10**5
MAX_M = 10**6

def vhod(n, robovi, r=None, premesaj=True):
    robovi = list(robovi)
    if r and premesaj:
        r.shuffle(robovi)
        robovi = [(b, a) if r.random() < 0.5 else (a, b) for a, b in robovi]
    return [(n, len(robovi))] + robovi

def preimenuj(r, n, robovi):
    """Naključno preimenuje otroke 1..n."""
    p = list(range(1, n + 1))
    r.shuffle(p)
    return [(p[a - 1], p[b - 1]) for a, b in robovi]

def dvodelen(r, n, m, povezan=False):
    """Naključen dvodelen graf (skrita razdelitev) z m različnimi robovi.
    povezan: najprej naključno vpeto drevo (en sam del)."""
    stran = [r.randint(0, 1) for _ in range(n + 1)]
    if n >= 2 and len(set(stran[1:])) == 1:
        stran[1] ^= 1
    L = [i for i in range(1, n + 1) if stran[i] == 0]
    D = [i for i in range(1, n + 1) if stran[i] == 1]
    m = min(m, len(L) * len(D))
    robovi = set()
    if povezan:
        vozlisca = list(range(1, n + 1))
        r.shuffle(vozlisca)
        for k in range(1, n):
            v = vozlisca[k]
            kandidati = [vozlisca[x] for x in (r.randrange(k) for _ in range(20)) if stran[vozlisca[x]] != stran[v]]
            if not kandidati:
                drugi = D if stran[v] == 0 else L
                kandidati = [r.choice(drugi)]
            u = kandidati[0]
            robovi.add((min(u, v), max(u, v)))
    while len(robovi) < m:
        a, b = r.choice(L), r.choice(D)
        robovi.add((min(a, b), max(a, b)))
    return list(robovi)

def pokvari(r, n, robovi):
    """Doda rob med dvema otrokoma iste barve v isti komponenti (liha kontura → -1)."""
    sos = {}
    for a, b in robovi:
        sos.setdefault(a, []).append(b)
        sos.setdefault(b, []).append(a)
    obstojeci = set((min(a, b), max(a, b)) for a, b in robovi)
    for _ in range(100):
        s = r.choice(list(sos))
        barva, vrsta = {s: 0}, [s]
        for u in vrsta:
            for v in sos[u]:
                if v not in barva:
                    barva[v] = 1 - barva[u]
                    vrsta.append(v)
        enake = [v for v in vrsta if barva[v] == 0 and v != s]
        r.shuffle(enake)
        for v in enake[:50]:
            if (min(s, v), max(s, v)) not in obstojeci:
                return robovi + [(s, v)]
    return robovi

def nakljucen(n, m, povezan=False, slab=False):
    def f(r):
        rob = dvodelen(r, n, m - 1 if slab else m, povezan)
        if slab:
            rob = pokvari(r, n, rob)
        return vhod(n, rob, r)
    return f

def pot(n, liha=False):
    """Pot čez vse otroke v naključnem vrstnem redu (globoka rekurzija); liha: zaprta v liho konturo."""
    def f(r):
        p = list(range(1, n + 1))
        r.shuffle(p)
        rob = list(zip(p, p[1:]))
        if liha:
            rob.append((p[-1], p[0]) if n % 2 == 1 else (p[-2], p[0]))
        return vhod(n, rob, r)
    return f

def zvezda(n):
    def f(r):
        c = r.randint(1, n)
        return vhod(n, [(c, i) for i in range(1, n + 1) if i != c], r)
    return f

def poln_dvodelen(a, b, n=None):
    """K_{a,b} na naključnih otrocih (gost graf)."""
    def f(r):
        nn = n or a + b
        izbrani = r.sample(range(1, nn + 1), a + b)
        L, D = izbrani[:a], izbrani[a:]
        return vhod(nn, [(x, y) for x in L for y in D], r)
    return f

def komponente(n, m, slaba_zadnja=False):
    """Veliko majhnih komponent; slaba_zadnja: liha kontura le v komponenti z
    največjimi številkami otrok."""
    def f(r):
        rob, zac = [], 1
        while zac <= n:
            k = min(n - zac + 1, r.randint(1, 12))
            lokalni = dvodelen(r, k, r.randint(0, k * k // 4)) if k >= 2 else []
            rob += [(a + zac - 1, b + zac - 1) for a, b in lokalni]
            zac += k
        if slaba_zadnja:
            rob.append((n - 2, n - 1)); rob.append((n - 1, n)); rob.append((n - 2, n))
            rob = list(dict.fromkeys(rob))
        rob = rob[:m] if not slaba_zadnja else rob[-m:]
        return vhod(n, rob, r)
    return f

def mesano(n, m, izbira):
    def f(r):
        if izbira == 0: return nakljucen(n, m)(r)
        if izbira == 1: return nakljucen(n, m, povezan=True)(r)
        if izbira == 2: return nakljucen(n, m, slab=True)(r)
        if izbira == 3: return nakljucen(n, m, povezan=True, slab=True)(r)
        if izbira == 4: return komponente(n, m)(r)
        return pot(n, r.random() < 0.3)(r)
    return f

javni = [
    ("primer 1 iz naloge", iz_datoteke("primer.in")),
    ("primer 2 iz naloge", "8 8\n1 2\n1 4\n2 3\n4 3\n2 5\n1 5\n1 6\n7 8\n"),
    ("N = 2", "2 1\n2 1\n"),
    ("požrešno barvanje 1..N odpove", "4 3\n1 4\n2 3\n3 4\n"),
    ("liha kontura v zadnji komponenti", "7 5\n1 2\n3 4\n5 6\n6 7\n5 7\n"),
    ("osamljeni otroci in majhne komponente", komponente(60, 40)),
    ("N = 1000, naključen dvodelen graf", nakljucen(1000, 3000)),
    ("N = 10^5, M = 5·10^5, dvodelen", nakljucen(MAX_N, 5 * 10**5)),
    ("N = 10^5, pot čez vse otroke", pot(MAX_N)),
    ("N = 10^5, M = 3·10^5, ena liha kontura", nakljucen(MAX_N, 3 * 10**5, povezan=True, slab=True)),
]

skriti = [
    ("N = 2, en par", "2 1\n1 2\n"),
    ("trikotnik", "3 3\n1 2\n2 3\n3 1\n"),
    ("najmanjši otrok komponente ni prvi v vhodu", "6 4\n6 5\n5 4\n3 2\n6 3\n"),
    ("liha kontura dolžine 99 999", pot(MAX_N - 1, liha=True)),
    ("zvezda", zvezda(1000)),
    ("veliko komponent, liha kontura v zadnji", komponente(5000, 10**4, slaba_zadnja=True)),
]
for j in range(24):                                    # geometrijsko N od 10 do 10^5
    n = round(10 * 10**4 ** (j / 23))
    skriti.append((f"N = {n}", mesano(n, min(MAX_M, 5 * n), j % 6)))
skriti += [
    ("N = 10^5, M = 10^6, dvodelen", nakljucen(MAX_N, MAX_M)),
    ("N = 10^5, M = 10^6, povezan, ena liha kontura", nakljucen(MAX_N, MAX_M, povezan=True, slab=True)),
    ("K_{1000,1000}", poln_dvodelen(1000, 1000, MAX_N)),
    ("N = 10^5, zvezda", zvezda(MAX_N)),
    ("N = 10^5, liha kontura", pot(MAX_N - 1, liha=True)),
    ("N = 10^5, veliko majhnih komponent", komponente(MAX_N, MAX_M)),
    ("N = 10^5, veliko komponent, liha kontura v zadnji", komponente(MAX_N, MAX_M, slaba_zadnja=True)),
    ("N = 10^5, M = 10^5, povezan dvodelen", nakljucen(MAX_N, MAX_N, povezan=True)),
    ("N = 10^5, M = 10^6, povezan dvodelen", nakljucen(MAX_N, MAX_M, povezan=True)),
    ("N = 10^5, pot čez vse otroke", pot(MAX_N)),
]
assert len(javni) == 10 and len(skriti) == 40

def veljaven(v):
    s = list(map(int, v.split()))
    n, m = s[0], s[1]
    assert 1 <= n <= MAX_N and 1 <= m <= MAX_M and len(s) == 2 + 2 * m, "N, M"
    pari = set()
    for k in range(m):
        a, b = s[2 + 2 * k], s[3 + 2 * k]
        assert a != b and 1 <= a <= n and 1 <= b <= n, "par"
        pari.add((min(a, b), max(a, b)))
    assert len(pari) == m, "vsak par le enkrat"

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 6), *range(11, 14)]   # 2^N, le N do ~20

generiraj(testi, resitev="razporeditev_ai.cpp", veljaven=veljaven,
          preveri=[("razporeditev_brute.py", BRUTE)])
