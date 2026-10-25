/* Exhaustive search for one-starter cyclic strength-3 covering arrays over Z_3 (Phase 4, target A).
 *
 * Variant A (columns Z_n, k = n):          rows x shifted by i, plus s, i in Z_n, s in Z_3; + 3 constant rows.
 *                                          N = 3n + 3.
 * Variant B (columns Z_n + {inf}, k = n+1): as A, with x_inf = 0 (WLOG), so N = 3n + 3 = 3k.
 * Variant C (columns Z_n, k = n):          as A but WITHOUT the constant rows, N = 3n = 3k; the pairs must
 *                                          then cover all of Z_3^2, including (0,0).
 *
 * Strength 3 holds iff (docs/phase-4/plan.md, proof in docs/proofs/cyclic-starter.md):
 *   for all 0 < a < b < n: { (x[j+a]-x[j], x[j+b]-x[j]) : j in Z_n } contains Z_3^2 \ {(0,0)};
 *   variant B also: for all 0 < a < n: { (x[j+a]-x[j], -x[j]) : j } contains Z_3^2 \ {(0,0)}.
 * The constant rows supply (u,u,u). Starters are enumerated with x[0] = 0. For A and C this is WLOG by adding
 * a constant; for B (where adding a constant is not a symmetry) it is WLOG by rotation, since a valid B starter
 * must contain a 0. Proof: docs/proofs/cyclic-starter.md.
 *
 * Usage: cyclic_starter VARIANT n [max_print]    VARIANT is A, B or C
 * Prints "found <x>" per solution (up to max_print), then "count <c> checked <m>".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned FULL = 0x1FEu; /* codes 1..8 (code = 3*d1 + d2, (0,0) = 0 excluded); 0x1FF for variant C */

static int n;
static int x[64];

static int pair_ok(int a, int b) {
    unsigned seen = 0;
    for (int j = 0; j < n; j++) {
        int d1 = (x[(j + a) % n] - x[j] + 3) % 3;
        int d2 = (x[(j + b) % n] - x[j] + 3) % 3;
        seen |= 1u << (3 * d1 + d2);
        if ((seen & FULL) == FULL) return 1;
    }
    return 0;
}

static int inf_ok(int a) {
    unsigned seen = 0;
    for (int j = 0; j < n; j++) {
        int d1 = (x[(j + a) % n] - x[j] + 3) % 3;
        int d2 = (3 - x[j]) % 3;
        seen |= 1u << (3 * d1 + d2);
        if ((seen & FULL) == FULL) return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s A|B|C n [max_print]\n", argv[0]); return 2; }
    int variant_b = argv[1][0] == 'B';
    if (argv[1][0] == 'C') FULL = 0x1FFu;
    n = atoi(argv[2]);
    long max_print = argc > 3 ? atol(argv[3]) : 20;
    if (n < 3 || n > 40) { fprintf(stderr, "bad n\n"); return 2; }
    long long total = 1, count = 0, checked = 0;
    for (int i = 1; i < n; i++) total *= 3;
    memset(x, 0, sizeof x);
    for (long long idx = 0; idx < total; idx++) {
        long long r = idx;
        for (int i = 1; i < n; i++) { x[i] = (int)(r % 3); r /= 3; }
        checked++;
        int ok = 1;
        if (variant_b)
            for (int a = 1; a < n && ok; a++) ok = inf_ok(a);
        for (int a = 1; a < n && ok; a++)
            for (int b = a + 1; b < n && ok; b++) ok = pair_ok(a, b);
        if (ok) {
            if (count < max_print) {
                printf("found ");
                for (int i = 0; i < n; i++) printf("%d", x[i]);
                printf("\n");
            }
            count++;
        }
    }
    printf("count %lld checked %lld\n", count, checked);
    return 0;
}
