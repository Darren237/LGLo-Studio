# From LGLo source to a native program

[English overview](../README.md) · [Présentation française](../README.fr.md) · [Détails en français](Phase-3.md)

```mermaid
flowchart TD
  editor["Studio · React + Monaco"] --> api["Python · local HTTP server"]
  cli["Compiler CLI"] --> input["LGLo source"]
  api --> input
  input --> lex["Flex · tokens and positions"]
  lex --> parse["Bison + C · grammar, scopes and types"]
  parse -->|invalid| diag["Diagnostics · line and column"]
  parse -->|valid| ast["Typed AST · JSON"]
  ast --> lower["Lowering · routines and instructions"]
  lower --> ir["IR · JSON"]
  ir --> emit["C11 + runtime checks"]
  emit -->|explicit compilation| gcc["GCC"]
  gcc --> exe["Native program"]
  exe -->|Studio run| console["Console · input and output"]
```

## Follow a recursive call

In [factorielle.lglo](../examples/factorielle.lglo), the expression `n * factorielle(n - 1)` combines a parameter reference, a call and two arithmetic operations.

1. The [scanner](../src/lglo.l) tracks token locations. The [grammar](../src/lglo.y) and [semantic checks](../src/semantics.c) resolve declarations and check types.
2. The [AST](../src/ast.c) retains source spans. A reference points to a declaration by line and column. The editor uses locations to navigate from a node to the source.
3. [Lowering](../tools/lower.py) represents routines, parent scopes, temporaries and instructions explicitly. The [C generator](../tools/emit_c.py) uses lexical links for nested routines and embeds the [runtime](../src/runtime.h).
4. [The driver](../tools/compile.py) runs GCC. The CLI writes the AST, IR, C and executable beside one another. It leaves execution to the caller.

## Studio boundary

[Studio](../tools/studio.py) serves the built interface on loopback. Analysis updates the inspector without running the submitted program. An explicit compilation creates a temporary executable. Interactive execution streams output and input requests through [live.py](../tools/live.py).

The native process inherits local account permissions. The 5-second execution budget, 90-second input timeout per prompt and 128 KiB output cap limit resource use. They do not isolate the process. See [verification](Verification.md) for reproducible checks.
