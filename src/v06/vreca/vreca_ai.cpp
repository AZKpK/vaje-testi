// Uradna rešitev naloge vreča.
//
// Vrednosti so 1..10^6, zato hranimo stevec[x] (koliko x-ov je v vreči) in
// Fenwickovo drevo nad stevec za vsote na intervalu. Dodajanje in odstranjevanje
// (le če stevec[x] > 0) sta O(log V), poizvedba [a, b] je pref(b) - pref(a-1).
// Vsota odgovorov je lahko do 10^6 · 10^6 = 10^12 → long long.
#include <bits/stdc++.h>
using namespace std;

const int V = 1000000;
int stevec[V + 1];
int fen[V + 1];

void dodaj(int x, int d) {
    for (; x <= V; x += x & -x) fen[x] += d;
}

int pref(int x) {
    int s = 0;
    for (; x > 0; x -= x & -x) s += fen[x];
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    long long vsota = 0;
    for (int i = 0; i < n; i++) {
        int s, x;
        cin >> s >> x;
        if (s < 0) {
            stevec[x]++;
            dodaj(x, 1);
        } else if (s == 0) {
            if (stevec[x] > 0) {
                stevec[x]--;
                dodaj(x, -1);
            }
        } else {
            int a = min(s, x), b = max(s, x);
            vsota += pref(b) - pref(a - 1);
        }
    }
    cout << vsota << "\n";
}
