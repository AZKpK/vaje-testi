#!/usr/bin/env python3
# Generator testov za nalogo autocomplete (orodja/gen.py), prevzet iz aps1-judge.
# Ustvari testi/test01.in ... test50.in in pričakovane izhode *.out ter vanjo
# skopira splošni Makefile, zato je mapa testi/ samostojna:
#     make test name=<resitev>
# (mapa testi/ ni v gitu - vedno jo ustvariš znova s tem skriptom).
# Testi so enaki kot v judgu (isto seme): test01-10 so javni, 11-50 skriti.
#
#   test01–07   primer iz naloge in robni primeri
#   test08–10   veliki, tik pod omejitvami (sum|S| ≈ sum|T| ≈ 10^6)
#   test11–17   skriti robni primeri
#   test18–37   naraščajoča velikost, sum|S| od 10 do 10^6 (geometrijsko)
#   test38–50   veliki v različnih oblikah
#
# Ker so besede različne in sum|S| ≤ 10^6, je N največ ~2,5·10^5 (vse besede
# dolžine 1–3 in čim več dolžine 4); M pa je lahko 10^6 (poizvedbe po eno črko).
#
# Pasti: poizvedba, ki je cela beseda ali daljša od vseh besed; gnezdene
# besede (a, aa, aaa, …); 10^6 kratkih poizvedb z ogromno zadetki (pregled
# vseh zadetkov ali urejenih besed od lower_bound naprej je prepočasen);
# dolge besede (10^5) s skupno predpono (vse predpone kot nizi v slovarju
# so O(|S|^2)); pomembnosti do 10^9.
#
# Pričakovane izhode izračuna autocomplete_ai.cpp (uradna rešitev iz judga), na
# manjših testih (BRUTE spodaj) se preverijo še z autocomplete_brute.py.
# Časovna omejitev v judgu je 2 s (make test T=2).
#
# Uporaba: python3 gen.py [-j PROCESOV] [-t 3-7]   (testi so vedno enaki)
import itertools, os, string, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "orodja"))
from gen import generiraj, iz_datoteke

MAX_N = MAX_M = 10**6
MAX_BESEDA, MAX_VSOTA, MAX_P = 10**5, 10**6, 10**9
ABC = string.ascii_lowercase

# --- besede

def nakljucne(r, vsota, dolzina, abc=ABC):
    """Različne naključne besede, dokler vsota dolžin ne doseže vsota.
    dolzina(r) → dolžina besede (zadnja se skrajša). Če različnih besed
    zmanjka (1000 ponovitev zapored), jih je manj."""
    besede, mnozica, skupaj, zapored = [], set(), 0, 0
    while skupaj < vsota and zapored < 1000:
        w = "".join(r.choices(abc, k=min(dolzina(r), MAX_BESEDA, vsota - skupaj)))
        if w in mnozica:
            zapored += 1
            continue
        mnozica.add(w)
        besede.append(w)
        skupaj, zapored = skupaj + len(w), 0
    return besede

def vse_kratke(r, vsota=MAX_VSOTA):
    """Vse besede dolžine 1–3 in naključne dolžine 4, dokler gre (največji N)."""
    besede = ["".join(t) for L in (1, 2, 3) for t in itertools.product(ABC, repeat=L)]
    ostane = (vsota - sum(map(len, besede))) // 4
    for k in r.sample(range(26**4), ostane):
        w = ""
        for _ in range(4):
            k, c = divmod(k, 26)
            w += ABC[c]
        besede.append(w)
    r.shuffle(besede)
    return besede

def dolge_s_skupno_predpono(r, stevilo, dolzina=MAX_BESEDA, rep=6):
    """stevilo različnih besed dolžine dolzina, ki se razlikujejo le v zadnjih rep črkah."""
    skupna = "".join(r.choices("ab", k=dolzina - rep))
    repi = set()
    while len(repi) < stevilo:
        repi.add("".join(r.choices(ABC, k=rep)))
    return [skupna + x for x in sorted(repi)]

# --- pomembnosti in poizvedbe

def pomembnosti(r, besede, nacin="nakljucno"):
    """Različne pomembnosti 1..10^9: naključno ali naraščajoče (po_vrsti) oz.
    padajoče (obratno) po abecednem redu besed."""
    p = r.sample(range(1, MAX_P + 1), len(besede))
    if nacin == "nakljucno":
        return p
    p.sort(reverse=nacin == "obratno")
    rezultat = [0] * len(besede)
    for mesto, i in enumerate(sorted(range(len(besede)), key=besede.__getitem__)):
        rezultat[i] = p[mesto]
    return rezultat

def poizvedbe(r, besede, vsota, vrste=("predpona", "predpona", "cela", "daljsa", "nakljucna"),
              najdaljsa=None, abc=ABC):
    """Poizvedbe s skupno dolžino do vsota (in največ MAX_M)."""
    q, skupaj = [], 0
    while len(q) < MAX_M:
        vrsta = r.choice(vrste)
        w = r.choice(besede)
        if vrsta == "predpona":
            t = w[:r.randint(1, len(w) if najdaljsa is None else min(len(w), najdaljsa))]
        elif vrsta in ("cela", "daljsa"):
            t = w
        elif vrsta == "daljsa" and len(w) < MAX_BESEDA:
            t = w + r.choice(abc)
        else:
            t = "".join(r.choices(abc, k=r.randint(1, najdaljsa or 6)))
        if skupaj + len(t) > vsota:
            break
        q.append(t)
        skupaj += len(t)
    return q or [besede[0][:1]]

def vhod(besede, p, q):
    return [len(besede)] + [f"{w} {x}" for w, x in zip(besede, p)] + [len(q)] + q

def test(besede, vsota_q, nacin="nakljucno", **k):
    """besede(r) → seznam besed; poizvedbe s skupno dolžino do vsota_q."""
    def f(r):
        b = besede(r)
        return vhod(b, pomembnosti(r, b, nacin), poizvedbe(r, b, vsota_q, **k))
    return f

def nakljucni(vsota, dolzina=lambda r: r.randint(1, 10), abc=ABC, **k):
    return test(lambda r: nakljucne(r, vsota, dolzina, abc), vsota, abc=abc, **k)

def mesano(vsota):
    """Naključna oblika za srednje teste."""
    def f(r):
        abc = r.choice([ABC, ABC, "ab", "abc"])
        izbira = r.randrange(4)
        if izbira == 0: dolzina = lambda r: r.randint(1, 5)
        elif izbira == 1: dolzina = lambda r: r.randint(1, 30)
        elif izbira == 2: dolzina = lambda r: r.randint(1, max(1, vsota // 5))
        else: dolzina = lambda r: r.choice([1, 2, 3, 50])
        return nakljucni(vsota, dolzina, abc, nacin=r.choice(["nakljucno", "po_vrsti", "obratno"]))(r)
    return f

def gnezdene(n):
    """a, aa, aaa, … (vsaka je predpona naslednje), poizvedbe a … a^(n+1) in b."""
    def f(r):
        b = ["a" * L for L in range(1, n + 1)]
        r.shuffle(b)
        return vhod(b, pomembnosti(r, b), ["a" * L for L in range(1, n + 2)] + ["b"])
    return f

def brez_zadetkov(r):
    b = nakljucne(r, 200, lambda r: r.randint(1, 8), "abcdefghijklm")
    q = ["".join(r.choices("nopqrstuvwxyz", k=r.randint(1, 8))) for _ in range(30)]
    return vhod(b, pomembnosti(r, b), q)

def majhna_abeceda(r):
    """Besede nad {a, b}, poizvedbe so vsi nizi nad {a, b} dolžine do 4."""
    b = nakljucne(r, 150, lambda r: r.randint(1, 6), "ab")
    q = ["".join(t) for L in range(1, 5) for t in itertools.product("ab", repeat=L)]
    return vhod(b, pomembnosti(r, b), q)

def ena_dolga(r):
    """Ena beseda dolžine 10^5 - 1 in nekaj kratkih, poizvedbe so njene dolge
    predpone ali za črko daljše od nje."""
    dolga = "".join(r.choices("ab", k=MAX_BESEDA - 1))
    b = [dolga] + nakljucne(r, 1000, lambda r: r.randint(1, 10), "ab")
    b = list(dict.fromkeys(b))
    q, skupaj = [], 0
    while True:
        t = dolga[:r.randint(1, MAX_BESEDA)] if r.random() < 0.9 else dolga + "a"
        if skupaj + len(t) > MAX_VSOTA: break
        q.append(t)
        skupaj += len(t)
    return vhod(b, pomembnosti(r, b), q)

def kratke_po_crki(r, nacin="nakljucno"):
    """Največ besed (vse kratke), 10^6 poizvedb po eno črko."""
    b = vse_kratke(r)
    return vhod(b, pomembnosti(r, b, nacin), [r.choice(ABC) for _ in range(MAX_M)])

def kratke_kratke_poizvedbe(r):
    """Največ besed, 5·10^5 poizvedb dolžine 2 (vsaka ima zadetke)."""
    b = vse_kratke(r)
    return vhod(b, pomembnosti(r, b), ["".join(r.choices(ABC, k=2)) for _ in range(MAX_VSOTA // 2)])

def dolge_skupne(stevilo, dolzina=MAX_BESEDA):
    """Dolge besede s skupno predpono; poizvedbe so cele besede ali skupna predpona."""
    def f(r):
        b = dolge_s_skupno_predpono(r, stevilo, dolzina)
        r.shuffle(b)
        q, skupaj = [], 0
        while True:
            w = r.choice(b)
            t = r.choice([w, w[:-3], w[:-6], w[:r.randint(1, dolzina)]])
            if skupaj + len(t) > MAX_VSOTA: break
            q.append(t)
            skupaj += len(t)
        return vhod(b, pomembnosti(r, b), q)
    return f

javni = [
    ("primer iz naloge", iz_datoteke("primer.in")),
    ("N = 1, poizvedba je cela beseda", "1\nabc 5\n3\nabc\na\nab\n"),
    ("poizvedba daljša od besede", "2\na 7\nb 3\n3\nab\na\nc\n"),
    ("gnezdene besede a, aa, aaa, …", gnezdene(20)),
    ("abeceda {a, b}, vse kratke poizvedbe", majhna_abeceda),
    ("nobena poizvedba nima zadetka", brez_zadetkov),
    ("sum|S| = 5000, naključno", nakljucni(5000)),
    ("največ besed, 10^6 poizvedb po eno črko", kratke_po_crki),
    ("N = 10^5 besed dolžine 10, poizvedbe so predpone",
        test(lambda r: nakljucne(r, MAX_VSOTA, lambda r: 10), MAX_VSOTA)),
    ("10 besed dolžine 10^5 s skupno predpono", dolge_skupne(10)),
]

skriti = [
    ("N = 1, ena črka", "1\nz 1000000000\n2\nz\na\n"),
    ("N = 1, poizvedba daljša od besede", "1\nab 1\n1\nabc\n"),
    ("ista poizvedba večkrat", "3\nab 2\nabc 3\nabd 1\n5\nab\nab\nabd\nab\nabd\n"),
    ("gnezdene besede, 300", gnezdene(300)),
    ("ena beseda dolžine 10^5 in njene predpone", ena_dolga),
    ("pomembnost narašča po abecedi",
        nakljucni(3000, lambda r: r.randint(1, 4), "abc", nacin="po_vrsti")),
    ("pomembnost pada po abecedi",
        nakljucni(3000, lambda r: r.randint(1, 4), "abc", nacin="obratno")),
]
for j in range(20):                                    # geometrijsko sum|S| od 10 do 10^6
    s = round(10 * 10**5 ** (j / 19))
    skriti.append((f"sum|S| = {s}", mesano(s)))
skriti += [
    ("največ besed, poizvedbe po eno črko, pomembnost narašča po abecedi",
        lambda r: kratke_po_crki(r, "po_vrsti")),
    ("največ besed, poizvedbe po eno črko, pomembnost pada po abecedi",
        lambda r: kratke_po_crki(r, "obratno")),
    ("največ besed, 5·10^5 poizvedb dolžine 2", kratke_kratke_poizvedbe),
    ("100 besed dolžine 10^4 s skupno predpono", dolge_skupne(100, 10**4)),
    ("2 besedi dolžine 10^5 s skupno predpono", dolge_skupne(2)),
    ("abeceda {a, b}, besede do dolžine 20",
        nakljucni(MAX_VSOTA, lambda r: r.randint(1, 20), "ab")),
    ("gnezdene besede do dolžine 1400", gnezdene(1400)),
    ("besede dolžine 1–5, predpone in cele",
        nakljucni(MAX_VSOTA, lambda r: r.randint(1, 5))),
    ("besede dolžine 100, poizvedbe dolžine do 3",
        nakljucni(MAX_VSOTA, lambda r: 100, najdaljsa=3)),
    ("besede dolžine 1000, cele in daljše poizvedbe",
        nakljucni(MAX_VSOTA, lambda r: 1000, vrste=("cela", "daljsa"))),
    ("mešane dolžine, naključne poizvedbe",
        nakljucni(MAX_VSOTA, lambda r: r.choice([1, 2, 5, 20, 1000]), vrste=("nakljucna", "predpona"))),
    ("N = 10^5, pomembnost narašča po abecedi",
        nakljucni(MAX_VSOTA, lambda r: 10, nacin="po_vrsti")),
    ("N = 10^5, pomembnost pada po abecedi",
        nakljucni(MAX_VSOTA, lambda r: 10, nacin="obratno")),
]
assert len(javni) == 10 and len(skriti) == 40

def veljaven(v):
    vrstice = v.split("\n")
    assert vrstice[-1] == "", "\\n na koncu"
    N = int(vrstice[0])
    assert 1 <= N <= 10**6 and len(vrstice) >= N + 3, "N"
    besede, p = zip(*(x.split(" ") for x in vrstice[1:N + 1]))
    M = int(vrstice[N + 1])
    q = vrstice[N + 2:-1]
    assert 1 <= M <= 10**6 and len(q) == M, "M"
    assert len(set(besede)) == N, "različne besede"
    assert len(set(p)) == N and all(1 <= int(x) <= MAX_P for x in p), "P"
    crke = set(ABC)
    for niz in (besede, q):
        assert all(1 <= len(w) <= MAX_BESEDA and set(w) <= crke for w in niz), "nizi"
        assert sum(map(len, niz)) <= MAX_VSOTA, "vsota dolžin"

testi = [test for _, test in javni + skriti]
# brute je počasen, zato le na manjših testih
BRUTE = [*range(1, 8), *range(10, 37), 41, 42, 44, 47, 48]

generiraj(testi, resitev="autocomplete_ai.cpp", veljaven=veljaven,
          preveri=[("autocomplete_brute.py", BRUTE)])
