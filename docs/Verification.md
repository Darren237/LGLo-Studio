# Verification and release preparation

Use a Windows x64 PowerShell terminal with the [source prerequisites](../README.md). Define `CC`, `FLEX` or `BISON` for custom tool locations. The Windows launcher also accepts `LGLO_PYTHON`. Check each exit code before continuing.

~~~powershell
npm.cmd ci --prefix studio
npm.cmd run build --prefix studio
python tools/check_repo.py
python tools/test.py
python tools/test_studio.py
python tools/release.py --output artifacts
~~~

## Test the packaged application

Install Microsoft Edge and use a fresh extraction directory. Keep the Playwright driver outside the editor dependencies.

~~~powershell
npm.cmd install --prefix artifacts/browser --ignore-scripts playwright-core@1.56.1
$env:PLAYWRIGHT_CORE = (Resolve-Path artifacts/browser/node_modules/playwright-core).Path
$destination = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
Expand-Archive -Path artifacts/*Windows-x64.zip -DestinationPath $destination
$env:LGLO_TEST_ROOT = Join-Path $destination LGLo
node tests/studio.mjs
Remove-Item Env:LGLO_TEST_ROOT
~~~

The test creates a temporary browser profile and writes screenshots into the extracted copy. To refresh the tracked screenshots intentionally, run it without LGLO_TEST_ROOT. A local Playwright installation can be used by overriding PLAYWRIGHT_CORE.

## Release checklist

1. Confirm the package version, changelog and README examples match the tested commit.
2. Run [the workflow](../.github/workflows/quality.yml) manually from main. Successful manual runs retain the two ZIPs and SHA256SUMS for 14 days. Push and pull request checks do not upload archives.
3. Compare `Get-FileHash artifacts/*.zip -Algorithm SHA256` with SHA256SUMS. Inspect the extracted archives, test on a separate Windows machine and review the [notices](../NOTICE.md) for the selected toolchain.
4. For an approved release, use the tested commit, tag v0.5.0, the [release notes](../CHANGELOG.md), both ZIP files and SHA256SUMS. The workflow has read-only repository permissions and cannot publish releases.

## Vérification en français

Les commandes ci-dessus reconstruisent Studio, contrôlent la documentation et lancent les tests natifs et interactifs. Le test Edge cible une copie extraite dans un nouveau dossier. Comparez les empreintes des archives avec SHA256SUMS avant diffusion. La publication reste manuelle. Consultez le [rapport détaillé](Phase-5.md).

The release suite adds a ninth Studio check to the eight in the original validation report. It simulates an input prompt occurring on the same clock tick as process startup.
