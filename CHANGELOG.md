# LGLo Studio release notes

## 0.5.0 · Release candidate

- Run programs with interactive input, sequential reads and cancellation.
- Display the first input prompt even when it shares the session start timestamp.
- Inspect the syntax tree, declarations, intermediate instructions and C alongside the source.
- Compile a trusted program to a downloadable Windows executable.
- Reproduce the factorial and addition demos from the bundled examples.
- Build separate Windows x64 and source archives with SHA-256 checksums.

The interface is in French. Windows requires Python and GCC. Execution is local and unsandboxed. See the [validation report](docs/Phase-5.md) for the tested environment and limits.
