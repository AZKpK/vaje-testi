# Autocomplete naivno: za vsako poizvedbo pregleda vse besede in izbere
# najpomembnejšo med tistimi, ki se začnejo s poizvedbo (0, če je ni).
import sys

t = sys.stdin.read().split()
N = int(t[0])
besede = [(t[1 + 2 * i], int(t[2 + 2 * i])) for i in range(N)]
M = int(t[1 + 2 * N])
for T in t[2 + 2 * N:2 + 2 * N + M]:
    kandidati = [(p, i) for i, (s, p) in enumerate(besede, 1) if s.startswith(T)]
    print(max(kandidati)[1] if kandidati else 0)
