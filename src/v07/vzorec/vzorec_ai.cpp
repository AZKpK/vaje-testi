// Uradna rešitev naloge vzorec.
//
// zac[k][i] = najmanjši začetek z, pri katerem se predpona S[0..k) ujema s
// T[z..i) (INF, če takega ni); zac[0][i] = i.
//   črka / ?:  zac[k+1][i+1] = zac[k][i], če se S[k] ujema s T[i]
//   *:         zac[k+1][i]   = min(zac[k][i], zac[k+1][i-1])  (* pogoltne T[i-1])
// Najmanjši začetek ujemanja je z* = min_i zac[|S|][i], najkrajši konec pa
// najmanjši i z zac[|S|][i] = z* (vsako ujemanje z začetkom z* ima tak i).
// Ujemanje je prazno le, če je S same zvezdice – takrat je odgovor "0 0".
// O(|S| · |T|) na par, hranimo le dve vrstici.
#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin >> n;
    while (n--) {
        string S, T;
        cin >> S >> T;
        int ls = S.size(), lt = T.size();
        if (S.find_first_not_of('*') == string::npos) {
            cout << "0 0\n";
            continue;
        }
        const int INF = INT_MAX;
        vector<int> prej(lt + 1), zdaj(lt + 1);
        iota(prej.begin(), prej.end(), 0);
        for (int k = 0; k < ls; k++) {
            char c = S[k];
            if (c == '*') {
                zdaj[0] = prej[0];
                for (int i = 1; i <= lt; i++) zdaj[i] = min(prej[i], zdaj[i - 1]);
            } else {
                zdaj[0] = INF;
                for (int i = 0; i < lt; i++)
                    zdaj[i + 1] = (c == '?' || c == T[i]) ? prej[i] : INF;
            }
            swap(prej, zdaj);
        }
        int z = *min_element(prej.begin(), prej.end());
        if (z == INF) {
            cout << "-1\n";
        } else {
            int i = find(prej.begin(), prej.end(), z) - prej.begin();
            cout << z << " " << i - 1 << "\n";
        }
    }
}
