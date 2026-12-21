#include "lglo.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef union Block {
    union Block *next;
    max_align_t alignment;
} Block;

static Block *blocks;

void *allocate(size_t size) {
    Block *b = size <= SIZE_MAX - sizeof(Block) ? calloc(1, sizeof(Block) + size) : NULL;
    if (!b) {
        fputs("LGLo : mémoire insuffisante.\n", stderr);
        exit(2);
    }
    b->next = blocks;
    blocks = b;
    return b + 1;
}

char *copy_text(const char *s, size_t len) {
    if (len == SIZE_MAX) exit(2);
    char *text = allocate(len + 1);
    memcpy(text, s, len);
    return text;
}

void release_all(void) {
    while (blocks) {
        Block *b = blocks;
        blocks = b->next;
        free(b);
    }
}
