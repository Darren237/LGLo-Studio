![LGLo Studio — Des mots-clés français au code natif](docs/assets/banner.svg)

[English](README.md) · [Architecture](docs/Architecture.md) · [Guide du langage](docs/Langage.md) · [Historique](CHANGELOG.md)

# LGLo Studio

[![Windows CI](https://github.com/Darren237/LGLo-Studio/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/Darren237/LGLo-Studio/actions/workflows/quality.yml) · [Téléchargements](https://github.com/Darren237/LGLo-Studio/releases)

LGLo Studio réunit un éditeur et un compilateur pour un langage à mots-clés français. Écrivez une fonction récursive, explorez son arbre syntaxique et suivez sa traduction en instructions intermédiaires, en C puis en programme Windows.

J’ai commencé LGLo dans le cadre d’un projet de théorie des langages. J’ai ensuite développé la compilation native et un environnement de travail local accessible dans le navigateur. **[Darren Mpacko Ngole](https://github.com/Darren237)**

![Fonction récursive, arbre syntaxique et résultat 120](docs/Studio.png)

## Démonstration en deux minutes

1. Ouvrez [factorielle.lglo](examples/factorielle.lglo). Cliquez sur un nœud de l’**AST** pour retrouver sa ligne. Les vues **IR** et **C** montrent la traduction de la récursivité.
2. Appuyez sur **F5**. La console affiche **120**. Cliquez sur **.exe** pour télécharger le programme Windows.
3. Lancez [somme.lglo](examples/somme.lglo). Saisissez **8** puis **13** en validant chaque valeur. Le résultat est **21**.

~~~text
debut
    var premier, second : entier;
    lire(premier);
    lire(second);
    ecrire(premier + second);
fin
~~~

[Console interactive](docs/Studio-console.png) · [Thème clair](docs/Studio-clair.png) · [Guide du Studio](docs/Studio.md)

## Lancer Studio sous Windows x64

**Depuis l’archive Windows** — Extrayez le dossier complet dans un emplacement accessible en écriture. Installez Python 3.10 ou plus récent et GCC compatible C11, testé avec MSYS2 UCRT64. Double-cliquez sur **LGLo Studio.cmd** et gardez sa fenêtre ouverte. L’archive inclut l’éditeur et le frontal LGLo.

**Depuis un clone Git** — Ajoutez Flex 2.6.4, Bison 3.7.4 ou plus récent et Node.js 22 avec npm. Lancez ces commandes dans PowerShell à la racine du dépôt. Arrêtez-vous en cas d’échec.

~~~powershell
npm.cmd ci --prefix studio
npm.cmd run build --prefix studio
python tools/build.py
python tools/studio.py
~~~

Le serveur écoute par défaut sur `127.0.0.1:47321`. **Exécutez uniquement des programmes de confiance.** Les exécutables utilisent les droits de votre compte. Le navigateur conserve les brouillons. Utilisez **Ctrl + S** pour télécharger votre fichier.

## Utiliser le compilateur en ligne de commande

~~~powershell
python tools/compile.py examples/factorielle.lglo
if ($LASTEXITCODE -eq 0) { .\build\programs\factorielle.exe }
~~~

Les fichiers `.ast.json`, `.ir.json` et `.c` correspondants se trouvent dans `build/programs/`. Vérifiez le code de sortie avant de lancer un programme. Un ancien exécutable peut subsister après un échec.

[Schéma des étapes de compilation](docs/Architecture.md)

## Vérifications

| Contrôles locaux sous Windows pour la version 0.5.0 | Couverture |
| --- | --- |
| 97 cas du frontal | Lexique, syntaxe, diagnostics, portées et positions de l’AST |
| 22 scénarios natifs | Code généré, erreurs d’exécution et refus attendus |
| 8 tests de Studio | Saisie, arrêt, limites de ressources et requêtes invalides |
| Parcours dans Edge | Archive extraite, téléchargement, édition et exécution interactive |

[Reproduire les tests](docs/Verification.md) · [Conception du compilateur](docs/Phase-3.md) · [Rapport de validation](docs/Phase-5.md)

## Droits

Aucune licence libre n’a été choisie pour le code original. Consultez les [droits et dépendances](NOTICE.md) et les [mentions des composants tiers](studio/THIRD-PARTY.txt).
