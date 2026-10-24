/* ca_check - covering-array verifier (independent of ca-tools' ca_verify.c).
 *
 * Checks that an N x k array over {0..v-1} covers every t-tuple on every set of t columns.
 * Same input format and rules as ca/verify/core.py:
 *   - one row per line, entries separated by whitespace or commas;
 *   - don't-care tokens '*', '-', 'x', 'NA', '-1' contribute nothing to a column set that
 *     contains them (the "promise" rule);
 *   - no 1-based auto-shift: a symbol outside 0..v-1 is an error.
 *
 * Usage:
 *   ca_check FILE t v                one array
 *   ca_check --manifest LIST         one "t v FILE" per line (FILE may contain spaces);
 *                                    prints "FILE<TAB>status" per line
 * Exit status (single-array mode): 0 verified, 1 gaps found, 2 error.
 * In manifest mode the status column is 0/1/2 per array and the process exits 0 unless the
 * manifest itself cannot be read.
 *
 * Build: cc -O2 -std=c99 -o ca_check ca_check.c
 */
#include <ctype.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define WILD (-1)
#define MAX_T 16
#define MAX_EXAMPLES 10

typedef struct {
    int n, k;
    int8_t *a; /* n x k, row-major */
} Array;

static int is_sep(int c) { return c == ' ' || c == '\t' || c == ',' || c == '\r'; }

/* Parse one token starting at *p. Returns 0 on success, -1 on a bad token. */
static int parse_token(const char **p, int *out) {
    const char *s = *p;
    const char *e = s;
    while (*e && !is_sep((unsigned char)*e) && *e != '\n') e++;
    size_t len = (size_t)(e - s);
    *p = e;
    if ((len == 1 && (*s == '*' || *s == '-' || *s == 'x' || *s == 'X')) ||
        (len == 2 && tolower((unsigned char)s[0]) == 'n' && tolower((unsigned char)s[1]) == 'a') ||
        (len == 2 && s[0] == '-' && s[1] == '1')) {
        *out = WILD;
        return 0;
    }
    if (len == 0 || len > 4) return -1;
    int val = 0;
    for (size_t i = 0; i < len; i++) {
        if (!isdigit((unsigned char)s[i])) return -1;
        val = val * 10 + (s[i] - '0');
    }
    *out = val;
    return 0;
}

static char *slurp(const char *path, char *err, size_t errlen) {
    FILE *f = fopen(path, "rb");
    if (!f) { snprintf(err, errlen, "cannot open %s", path); return NULL; }
    size_t cap = 1 << 16, len = 0;
    char *buf = malloc(cap + 1);
    size_t got;
    while (buf && (got = fread(buf + len, 1, cap - len, f)) > 0) {
        len += got;
        if (len == cap) { cap *= 2; buf = realloc(buf, cap + 1); }
    }
    fclose(f);
    if (!buf) { snprintf(err, errlen, "out of memory"); return NULL; }
    buf[len] = '\0';
    return buf;
}

static int read_array(const char *path, int v, Array *out, char *err, size_t errlen) {
    char *text = slurp(path, err, errlen);
    if (!text) return -1;
    size_t cap = 1 << 12, used = 0;
    int8_t *a = malloc(cap);
    int k = -1, n = 0, lineno = 0;
    const char *p = text;
    while (*p) {
        lineno++;
        int cols = 0;
        while (*p && *p != '\n') {
            while (is_sep((unsigned char)*p)) p++;
            if (!*p || *p == '\n') break;
            int val;
            if (parse_token(&p, &val) != 0) {
                snprintf(err, errlen, "line %d: bad entry", lineno);
                goto fail;
            }
            if (val != WILD && val >= v) {
                snprintf(err, errlen, "line %d: symbol %d outside 0..%d", lineno, val, v - 1);
                goto fail;
            }
            if (used == cap) { cap *= 2; a = realloc(a, cap); if (!a) goto oom; }
            a[used++] = (int8_t)val;
            cols++;
        }
        if (*p == '\n') p++;
        if (cols == 0) continue;
        if (k == -1) k = cols;
        else if (cols != k) {
            snprintf(err, errlen, "line %d: ragged row (%d entries, expected %d)", lineno, cols, k);
            goto fail;
        }
        n++;
    }
    free(text);
    if (n == 0) { free(a); snprintf(err, errlen, "empty array"); return -1; }
    out->n = n; out->k = k; out->a = a;
    return 0;
oom:
    snprintf(err, errlen, "out of memory");
fail:
    free(text); free(a);
    return -1;
}

/* Returns 0 verified, 1 gaps, 2 error; prints the summary to `out` if non-NULL. */
static int check(const Array *A, int t, int v, FILE *out) {
    if (t < 1 || t > MAX_T || v < 2 || v > 127) { if (out) fprintf(out, "error: bad t or v\n"); return 2; }
    if (A->k < t) { if (out) fprintf(out, "error: fewer columns than t\n"); return 2; }
    long long full = 1;
    for (int i = 0; i < t; i++) {
        full *= v;
        if (full > (1LL << 34)) { if (out) fprintf(out, "error: v^t too large\n"); return 2; }
    }
    size_t words = (size_t)((full + 63) / 64);
    uint64_t *seen = malloc(words * sizeof(uint64_t));
    if (!seen) { if (out) fprintf(out, "error: out of memory\n"); return 2; }

    int c[MAX_T];
    for (int i = 0; i < t; i++) c[i] = i;
    long long sets = 0, gap_sets = 0, missing = 0;
    int n_ex = 0, ex_cols[MAX_EXAMPLES][MAX_T];
    long long ex_code[MAX_EXAMPLES];

    for (;;) {
        memset(seen, 0, words * sizeof(uint64_t));
        long long covered = 0;
        for (int r = 0; r < A->n; r++) {
            const int8_t *row = A->a + (size_t)r * A->k;
            long long code = 0;
            int j;
            for (j = 0; j < t; j++) {
                int s = row[c[j]];
                if (s == WILD) break;
                code = code * v + s;
            }
            if (j < t) continue;
            uint64_t bit = 1ULL << (code & 63);
            if (!(seen[code >> 6] & bit)) { seen[code >> 6] |= bit; covered++; }
        }
        sets++;
        if (covered < full) {
            gap_sets++;
            missing += full - covered;
            if (n_ex < MAX_EXAMPLES) {
                long long code = 0;
                while (seen[code >> 6] & (1ULL << (code & 63))) code++;
                memcpy(ex_cols[n_ex], c, sizeof(int) * t);
                ex_code[n_ex++] = code;
            }
        }
        /* next combination in lexicographic order */
        int i = t - 1;
        while (i >= 0 && c[i] == A->k - t + i) i--;
        if (i < 0) break;
        c[i]++;
        for (int j = i + 1; j < t; j++) c[j] = c[j - 1] + 1;
    }
    free(seen);

    if (out) {
        if (gap_sets == 0) {
            fprintf(out, "VERIFIED: CA(N=%d; t=%d, k=%d, v=%d) - all %lld column sets cover all %lld tuples\n",
                    A->n, t, A->k, v, sets, full);
        } else {
            fprintf(out, "NOT A COVERING ARRAY: %lld of %lld column sets have gaps (%lld missing tuples total)\n",
                    gap_sets, sets, missing);
            for (int e = 0; e < n_ex; e++) {
                int digits[MAX_T];
                long long code = ex_code[e];
                for (int j = t - 1; j >= 0; j--) { digits[j] = (int)(code % v); code /= v; }
                fprintf(out, "  missing: columns (");
                for (int j = 0; j < t; j++) fprintf(out, "%d%s", ex_cols[e][j], j + 1 < t ? ", " : "");
                fprintf(out, ") tuple (");
                for (int j = 0; j < t; j++) fprintf(out, "%d%s", digits[j], j + 1 < t ? ", " : "");
                fprintf(out, ")\n");
            }
        }
    }
    return gap_sets == 0 ? 0 : 1;
}

static int run_one(const char *path, int t, int v, FILE *out) {
    char err[256];
    Array A;
    if (v < 2 || v > 127) { if (out) fprintf(out, "error: bad v\n"); return 2; }
    if (read_array(path, v, &A, err, sizeof err) != 0) {
        if (out) fprintf(out, "error: %s\n", err);
        return 2;
    }
    int rc = check(&A, t, v, out);
    free(A.a);
    return rc;
}

int main(int argc, char **argv) {
    if (argc == 3 && strcmp(argv[1], "--manifest") == 0) {
        FILE *m = fopen(argv[2], "r");
        if (!m) { fprintf(stderr, "cannot open manifest %s\n", argv[2]); return 2; }
        char line[4096], path[4000];
        int t, v;
        while (fgets(line, sizeof line, m)) {
            /* "t v PATH": the path is the rest of the line, so it may contain spaces */
            line[strcspn(line, "\r\n")] = '\0';
            if (sscanf(line, "%d %d %3999[^\n]", &t, &v, path) != 3) continue;
            printf("%s\t%d\n", path, run_one(path, t, v, NULL));
        }
        fclose(m);
        return 0;
    }
    if (argc != 4) {
        fprintf(stderr, "usage: %s FILE t v | --manifest LIST\n", argv[0]);
        return 2;
    }
    int rc = run_one(argv[1], atoi(argv[2]), atoi(argv[3]), stdout);
    return rc;
}
