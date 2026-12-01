// Uradna rešitev naloge razporeditev.
//
// Dvodelnost grafa z iskanjem v širino. Komponente so neodvisne, v vsaki je
// barvanje (če obstaja) določeno do zamenjave barv natančno, zato je
// leksikografsko najmanjše: najmanjši otrok komponente dobi skupino 1. Ker
// komponente začenjamo v vrstnem redu 1..N, je prvi obiskani otrok vsake
// komponente njen najmanjši. Če kakšna povezava povezuje isto barvo → -1.
// O(N + M), sosednost v obliki CSR (brez vector<vector>).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, m;
    cin >> n >> m;
    vector<int> a(m), b(m), zac(n + 2, 0);
    for (int k = 0; k < m; k++) {
        cin >> a[k] >> b[k];
        zac[a[k] + 1]++;
        zac[b[k] + 1]++;
    }
    for (int i = 1; i <= n + 1; i++) zac[i] += zac[i - 1];
    vector<int> sos(2 * m), poz(zac.begin(), zac.end());
    for (int k = 0; k < m; k++) {
        sos[poz[a[k]]++] = b[k];
        sos[poz[b[k]]++] = a[k];
    }
    vector<int> barva(n + 1, 0), vrsta(n);
    for (int s = 1; s <= n; s++) {
        if (barva[s]) continue;
        int glava = 0, rep = 0;
        vrsta[rep++] = s;
        barva[s] = 1;
        while (glava < rep) {
            int u = vrsta[glava++];
            for (int e = zac[u]; e < zac[u + 1]; e++) {
                int v = sos[e];
                if (!barva[v]) {
                    barva[v] = 3 - barva[u];
                    vrsta[rep++] = v;
                } else if (barva[v] == barva[u]) {
                    cout << "-1\n";
                    return 0;
                }
            }
        }
    }
    string izhod;
    izhod.reserve(2 * n);
    for (int i = 1; i <= n; i++) { izhod += char('0' + barva[i]); izhod += '\n'; }
    cout << izhod;
}
