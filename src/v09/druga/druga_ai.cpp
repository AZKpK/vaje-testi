// Uradna rešitev naloge druga.
//
// Dijkstra iz 0 najde eno najkrajšo pot P do N-1. Druga najkrajša enostavna
// pot Q != P mora izpustiti vsaj eno povezavo e s P (enostavna pot od 0 do
// N-1, ki vsebuje vse povezave P, je kar P). Zato je odgovor
//     min po e ∈ P  d_{G - e}(0, N-1),
// kjer je vsaka najkrajša pot v G - e (pozitivne uteži) enostavna in različna
// od P. Za vsako povezavo na P poženemo Dijkstro brez nje (s predčasnim
// koncem, ko pridemo do N-1 ali presežemo dosedanji najboljši odgovor).
// O(N · M log M) v najslabšem primeru (|P| ≤ N - 1).
#include <bits/stdc++.h>
using namespace std;

int n, m;
vector<int> zac, sos, ut, id;      // sosednost v obliki CSR
vector<int> dist;

// Dijkstra iz 0 brez povezave prepovedana; vrne razdaljo do n-1 ali INT_MAX
// (ne preiskuje dlje od meje). Če je stars ne-null, vanj zapiše povezavo do starša.
int dijkstra(int prepovedana, int meja, vector<int>* stars) {
    fill(dist.begin(), dist.end(), INT_MAX);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    dist[0] = 0;
    pq.push({0, 0});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d != dist[u]) continue;
        if (d >= meja) return INT_MAX;
        if (u == n - 1) return d;
        for (int k = zac[u]; k < zac[u + 1]; k++) {
            if (id[k] == prepovedana) continue;
            int v = sos[k], nd = d + ut[k];
            if (nd < dist[v]) {
                dist[v] = nd;
                if (stars) (*stars)[v] = k;
                pq.push({nd, v});
            }
        }
    }
    return INT_MAX;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin >> n >> m;
    vector<array<int, 3>> p(m);
    zac.assign(n + 1, 0);
    for (auto& [a, b, c] : p) {
        cin >> a >> b >> c;
        zac[a + 1]++;
        zac[b + 1]++;
    }
    for (int i = 0; i < n; i++) zac[i + 1] += zac[i];
    sos.resize(2 * m);
    ut.resize(2 * m);
    id.resize(2 * m);
    vector<int> poz(zac.begin(), zac.end() - 1);
    for (int e = 0; e < m; e++) {
        auto [a, b, c] = p[e];
        sos[poz[a]] = b, ut[poz[a]] = c, id[poz[a]++] = e;
        sos[poz[b]] = a, ut[poz[b]] = c, id[poz[b]++] = e;
    }
    dist.resize(n);

    vector<int> stars(n, -1);
    if (dijkstra(-1, INT_MAX, &stars) == INT_MAX) {
        cout << -1 << "\n";
        return 0;
    }
    vector<int> pot;                   // id-ji povezav na najkrajši poti
    for (int v = n - 1; v != 0;) {
        int k = stars[v];
        pot.push_back(id[k]);
        auto [a, b, c] = p[id[k]];
        v = (a == v) ? b : a;
    }
    int najbolje = INT_MAX;
    for (int e : pot) najbolje = min(najbolje, dijkstra(e, najbolje, nullptr));
    cout << (najbolje == INT_MAX ? -1 : najbolje) << "\n";
}
