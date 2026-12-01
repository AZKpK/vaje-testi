// Uradna rešitev naloge autocomplete. Iz nje se izračunajo vsi pričakovani izhodi,
// zato jo preveri.py primerja z brute na tisočih naključnih vhodih.
//
// Vse besede vstavimo v trie; v vsakem vozlišču hranimo najpomembnejšo
// besedo, ki gre skozenj (to so natanko besede s to predpono). Poizvedba se
// sprehodi po trie po črkah predpone in vrne besedo v končnem vozlišču oz.
// 0, če poti ni. Vozlišč je največ sum|S_i| + 1, zahtevnost
// O(26 · sum|S_i| + sum|T_j|). Vhod preberemo naenkrat (do ~20 MB).
#include <bits/stdc++.h>
using namespace std;

static vector<char> vhod;
static size_t poz = 0;

static void preskoci() {
    while (poz < vhod.size() && (vhod[poz] == ' ' || vhod[poz] == '\n' || vhod[poz] == '\r')) poz++;
}

static long long stevilo() {
    preskoci();
    long long x = 0;
    while (poz < vhod.size() && vhod[poz] >= '0' && vhod[poz] <= '9') x = 10 * x + (vhod[poz++] - '0');
    return x;
}

static pair<size_t, size_t> beseda() {          // [začetek, konec) v vhod
    preskoci();
    size_t z = poz;
    while (poz < vhod.size() && vhod[poz] >= 'a' && vhod[poz] <= 'z') poz++;
    return {z, poz};
}

int main() {
    char buf[1 << 16];
    size_t k;
    while ((k = fread(buf, 1, sizeof buf, stdin)) > 0) vhod.insert(vhod.end(), buf, buf + k);

    int n = stevilo();
    vector<array<int, 26>> otrok(1);
    vector<int> najboljsa(1, 0);                 // indeks najpomembnejše besede skozi vozlišče
    vector<int> pomembnost(n + 1, 0);
    size_t vozlisc = min(vhod.size(), (size_t)1000000) + 1;      // ≤ sum|S_i| + 1
    otrok.reserve(vozlisc);
    najboljsa.reserve(vozlisc);
    otrok[0].fill(0);
    for (int i = 1; i <= n; i++) {
        auto [z, kon] = beseda();
        pomembnost[i] = stevilo();
        int v = 0;
        if (pomembnost[i] > pomembnost[najboljsa[v]]) najboljsa[v] = i;
        for (size_t j = z; j < kon; j++) {
            int c = vhod[j] - 'a';
            if (!otrok[v][c]) {
                otrok[v][c] = otrok.size();
                otrok.emplace_back();
                otrok.back().fill(0);
                najboljsa.push_back(0);
            }
            v = otrok[v][c];
            if (pomembnost[i] > pomembnost[najboljsa[v]]) najboljsa[v] = i;
        }
    }

    int m = stevilo();
    string izhod;
    izhod.reserve(8 * (size_t)m);
    for (int q = 0; q < m; q++) {
        auto [z, kon] = beseda();
        int v = 0;
        for (size_t j = z; j < kon && v >= 0; j++) {
            v = otrok[v][vhod[j] - 'a'];
            if (!v) v = -1;
        }
        izhod += to_string(v < 0 ? 0 : najboljsa[v]);
        izhod += '\n';
    }
    fwrite(izhod.data(), 1, izhod.size(), stdout);
}
