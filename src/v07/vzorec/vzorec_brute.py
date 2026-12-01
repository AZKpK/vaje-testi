#!/usr/bin/env python3
# Brute za vzorec: vzorec prevedemo v regularni izraz (? → ., * → .*) in za
# vsak začetek po vrsti in vsak konec po vrsti preverimo celotno ujemanje.
import re, sys

def main():
    vrstice = sys.stdin.read().split("\n")
    n = int(vrstice[0])
    for vr in vrstice[1:n + 1]:
        S, T = vr.split(" ")
        izraz = re.compile("".join("." if c == "?" else ".*" if c == "*" else re.escape(c) for c in S))
        odgovor = "-1"
        for z in range(len(T)):
            for k in range(z + 1, len(T) + 1):
                if izraz.fullmatch(T, z, k):
                    odgovor = f"{z} {k - 1}"
                    break
            if odgovor != "-1":
                break
        print(odgovor)

main()
