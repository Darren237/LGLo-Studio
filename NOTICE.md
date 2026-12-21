# LGLo Studio · Rights and dependencies

Original project by Darren Mpacko Ngole. No open-source license has been granted for the original code, documentation or artwork. Contact the author before reusing those materials.

Le choix de licence pour les créations originales reste ouvert. Les mentions des composants tiers sont conservées séparément.

| Component | Role | Notice |
| --- | --- | --- |
| React, React DOM, Scheduler, Monaco Editor | Editor and interface | MIT and bundled notices |
| Lucide | Interface icons | ISC and accompanying notices |
| Inter, JetBrains Mono | Interface and code typography | SIL Open Font License 1.1 |

The [bundled notices](studio/THIRD-PARTY.txt) accompany the compiled interface. Versions are recorded in studio/package-lock.json in the source archive.

Flex and Bison generate scanner and parser code at build time. Their generated sources are excluded from Git. GCC, Python, Node.js, Flex and Bison are not shipped as standalone tools in the Windows archive. Before distributing a binary, review the notices applicable to the generated code and linked runtime for the actual build toolchain.
