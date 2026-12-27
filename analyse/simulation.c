/* Simule des parties complètes : le joueur 1 contre deux adversaires identiques.
   Lancé par comparer.py, qui écrit tables.bin (stratégies au format turquoises*25 + violets*5 + jaunes). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define PIONS 37
#define MAINS 22
#define NEUVE 21
#define ARRIVEE 25

static int32_t table[16][PIONS][MAINS];
static int i_pions[4][4][4], i_main[6][6];
static uint64_t graine = 88172645463325252ULL;

static uint32_t alea(uint32_t n) {
    graine ^= graine << 13; graine ^= graine >> 7; graine ^= graine << 17;
    return (uint32_t)(((graine >> 32) * n) >> 32);
}

/* Joue une manche, ajoute les points à score, renvoie le nombre de lancers. */
static int manche(const int *strategie, int *score) {
    int pions[3] = {0, 0, 0}, main[3] = {NEUVE, NEUVE, NEUVE};
    for (int t = 1;; t++) {
        int veut[3], suivante[3];
        for (int i = 0; i < 3; i++) {
            int v[3];
            for (int c = 0; c < 3; c++) v[c] = pions[c] ? (pions[c] - 1 - i + 3) % 3 + 1 : 0;
            int k = table[strategie[i]][i_pions[v[0]][v[1]][v[2]]][main[i]];
            int d[3] = {k / 25, k / 5 % 5, k % 5};
            for (int j = d[0] + d[1] + d[2]; j < 5; j++) {
                int f = alea(6);
                d[f < 3 ? 0 : f < 5 ? 1 : 2]++;
            }
            veut[i] = -1;
            for (int c = 0; c < 3; c++) if (d[c] == 5 && pions[c] != i + 1) veut[i] = c;
            suivante[i] = i_main[d[0]][d[1]];
        }
        for (int c = 0; c < 3; c++) {
            int l[3], n = 0;
            for (int i = 0; i < 3; i++) if (veut[i] == c) l[n++] = i;
            if (n) pions[c] = l[alea(n)] + 1;
        }
        for (int i = 0; i < 3; i++) main[i] = veut[i] >= 0 ? NEUVE : suivante[i];
        if ((pions[0] && pions[1] && pions[2]) || t >= 5000) {
            for (int c = 0; c < 3; c++) if (pions[c]) score[pions[c] - 1] += c + 1;
            return t;
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage : %s tables.bin nb_strategies nb_parties\n", argv[0]); return 1; }
    int ns = atoi(argv[2]), parties = atoi(argv[3]), i = 0;
    FILE *f = fopen(argv[1], "rb");
    if (!f || ns > 16 || fread(table, sizeof table[0], ns, f) != (size_t)ns) { fprintf(stderr, "tables illisibles\n"); return 1; }
    fclose(f);
    for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) for (int c = 0; c < 4; c++)
        if (!a || !b || !c) i_pions[a][b][c] = i++;
    i = 0;
    for (int a = 5; a >= 0; a--) for (int b = 5 - a; b >= 0; b--) i_main[a][b] = i++;
    for (int a = 0; a < ns; a++) for (int b = 0; b < ns; b++) {
        int s[3] = {a, b, b};
        double victoires = 0; long points = 0, manches = 0, lancers = 0;
        for (int p = 0; p < parties; p++) {
            int sc[3] = {0, 0, 0};
            while (sc[0] < ARRIVEE && sc[1] < ARRIVEE && sc[2] < ARRIVEE) {
                int avant = sc[0];
                lancers += manche(s, sc); manches++; points += sc[0] - avant;
            }
            int max = sc[0] > sc[1] ? sc[0] : sc[1], n = 0;
            if (sc[2] > max) max = sc[2];
            for (int j = 0; j < 3; j++) n += sc[j] == max;
            if (sc[0] == max) victoires += 1.0 / n;
        }
        printf("%d %d %.4f %.2f %.2f\n", a, b, (double)points / manches, 100 * victoires / parties, (double)lancers / manches);
        fflush(stdout);
    }
    return 0;
}
