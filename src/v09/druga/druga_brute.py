#!/usr/bin/env python3
# Brute za druga: z iskanjem v globino naštejemo vse enostavne poti od 0 do
# N-1, njihove dolžine uredimo in izpišemo drugo (oz. -1, če sta poti manj kot 2).
import sys

def main():
    t = list(map(int, sys.stdin.read().split()))
    n, m = t[0], t[1]
    sos = [[] for _ in range(n)]
    for i in range(m):
        a, b, c = t[2 + 3 * i: 5 + 3 * i]
        sos[a].append((b, c))
        sos[b].append((a, c))
    dolzine = []
    na_poti = [False] * n

    def dfs(u, d):
        if u == n - 1:
            dolzine.append(d)
            return
        na_poti[u] = True
        for v, c in sos[u]:
            if not na_poti[v]:
                dfs(v, d + c)
        na_poti[u] = False

    dfs(0, 0)
    dolzine.sort()
    print(dolzine[1] if len(dolzine) >= 2 else -1)

main()
