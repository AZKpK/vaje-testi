#!/usr/bin/env python3
# Brute za razporeditev: preizkusi vse razdelitve v leksikografskem vrstnem
# redu (1…1, 1…12, …) in izpiše prvo veljavno. O(2^N · M).
import itertools, sys

def main():
    t = list(map(int, sys.stdin.read().split()))
    n, m = t[0], t[1]
    pari = [(t[2 + 2 * k], t[3 + 2 * k]) for k in range(m)]
    for s in itertools.product((1, 2), repeat=n):
        if all(s[i - 1] != s[j - 1] for i, j in pari):
            print("\n".join(map(str, s)))
            return
    print(-1)

main()
