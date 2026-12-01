# Mediane naivno: po vsaki meritvi uredi vse do sedaj prebrane vrednosti in
# izpiše element na indeksu (n-1)//2.
import sys

N, *x = map(int, sys.stdin.read().split())
for n in range(1, N + 1):
    print(sorted(x[:n])[(n - 1) // 2])
