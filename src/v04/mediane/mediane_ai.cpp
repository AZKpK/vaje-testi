// Uradna rešitev naloge mediane. Iz nje se izračunajo vsi pričakovani izhodi,
// zato jo preveri.py primerja z brute na tisočih naključnih vhodih.
//
// Dve kopici: spodnja (max-kopica) hrani manjšo polovico z ceil(n/2)
// elementi, zgornja (min-kopica) večjo polovico. Mediana na indeksu
// floor((n-1)/2) je vrh spodnje kopice. Zahtevnost O(N log N).
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    priority_queue<int> spodnja;
    priority_queue<int, vector<int>, greater<int>> zgornja;
    string izhod;
    izhod.reserve(11 * n);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        if (spodnja.empty() || x <= spodnja.top()) spodnja.push(x);
        else zgornja.push(x);
        if (spodnja.size() > zgornja.size() + 1) {
            zgornja.push(spodnja.top());
            spodnja.pop();
        } else if (zgornja.size() > spodnja.size()) {
            spodnja.push(zgornja.top());
            zgornja.pop();
        }
        izhod += to_string(spodnja.top());
        izhod += '\n';
    }
    cout << izhod;
}
