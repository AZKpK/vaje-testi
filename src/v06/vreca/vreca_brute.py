#!/usr/bin/env python3
# Brute za vrečo: vreča je navaden seznam; poizvedba pregleda vse elemente.
import sys

def main():
    t = list(map(int, sys.stdin.read().split()))
    n = t[0]
    vreca = []
    vsota = 0
    for i in range(n):
        s, x = t[1 + 2 * i], t[2 + 2 * i]
        if s < 0:
            vreca.append(x)
        elif s == 0:
            if x in vreca:
                vreca.remove(x)
        else:
            a, b = min(s, x), max(s, x)
            vsota += sum(1 for y in vreca if a <= y <= b)
    print(vsota)

main()
