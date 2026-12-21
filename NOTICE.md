# LGLo Studio · Rights and dependencies

Original project by Darren Mpacko Ngole. No open-source license has been granted for the original code, documentation or artwork. Contact the author before reusing those materials.

Le choix de licence pour les créations originales reste ouvert. Les mentions des composants tiers sont conservées séparément.

| Component | Role | Notice |
| --- | --- | --- |
| React, React DOM, Scheduler, Monaco Editor | Editor and interface | MIT and bundled notices |
| Lucide | Interface icons | ISC and accompanying notices |
| Inter, JetBrains Mono | Interface and code typography | SIL Open Font License 1.1 |

The [bundled notices](studio/THIRD-PARTY.txt) accompany the compiled interface. Versions are recorded in studio/package-lock.json in the source archive.

Flex and Bison generate scanner and parser code at build time. Their generated sources are excluded from Git. GCC, Python, Node.js, Flex and Bison are not shipped as standalone tools in the Windows archive. The Windows x64 package includes the [MinGW-w64 runtime notices](licenses/native/COPYING.MinGW-w64-runtime.txt) and the [GCC Runtime Library Exception](licenses/native/COPYING.RUNTIME) with its [GPL text](licenses/native/COPYING3). These notices cover the respective third-party components. Check them against your toolchain if rebuilding the package. The bundled LGLo parser uses the standard Bison skeleton with its special exception for larger works.
