/* Runtime inlined into each generated, standalone C translation unit. */
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <errno.h>
#include <ctype.h>

static _Noreturn void fail(const char *at, const char *why) {
    fprintf(stderr, "%s: erreur d'execution : %s\n", at, why);
    exit(3);
}

static inline int64_t integer_op(char op, int64_t a, int64_t b, const char *at) {
    int64_t value;
    switch (op) {
    case '+': if (!__builtin_add_overflow(a,b,&value)) return value; break;
    case '-': if (!__builtin_sub_overflow(a,b,&value)) return value; break;
    case '*': if (!__builtin_mul_overflow(a,b,&value)) return value; break;
    case '/':
        if (!b) fail(at, "division par zero");
        if (a != INT64_MIN || b != -1) return a/b;
        break;
    }
    fail(at, "depassement entier");
}

static inline double real_op(char op, double a, double b, const char *at) {
    if (op == '/' && b == 0) fail(at, "division par zero");
    double v = op == '+' ? a+b : op == '-' ? a-b : op == '*' ? a*b : a/b;
    if (!isfinite(v)) fail(at, "depassement reel");
    return v;
}

static inline const char *token(const char *at) {
    if (getenv("LGLO_INTERACTIVE")) { putchar(30); fflush(stdout); }
    static char s[128];
    int c;
    size_t i=0;
    do { c=getchar(); } while (c!=EOF && isspace(c));
    while (c!=EOF && !isspace(c)) {
        if (i>=sizeof s-1 || !c) fail(at, "valeur illisible ou trop longue");
        s[i++]=(char)c;
        c=getchar();
    }
    if (!i) fail(at,"valeur manquante");
    s[i]=0;
    return s;
}

static inline int64_t read_entier(const char *at) {
    const char *s=token(at);
    char *end;
    errno=0;
    long long v=strtoll(s,&end,10);
    if (*end || errno) fail(at,"entier attendu");
    return (int64_t)v;
}
static inline double read_reel(const char *at) {
    const char *s=token(at);
    char *end;
    errno=0;
    double v=strtod(s,&end);
    if (*end || errno || !isfinite(v)) fail(at,"reel attendu");
    return v;
}
static inline bool read_bool(const char *at) {
    const char *s=token(at);
    if (!strcmp(s,"vrai")) return true;
    if (!strcmp(s,"faux")) return false;
    fail(at,"vrai ou faux attendu");
}
