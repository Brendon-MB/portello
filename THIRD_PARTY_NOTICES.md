# Portello attribution

Portello derives from Gatearr by HeklaLab and contributors. Original MIT copyright is retained in LICENSE. Historical notices below describe the inherited dependencies.

# Third-party components

Portello and its inherited Gatearr code remain MIT licensed. Bundled Cap components retain their upstream Apache-2.0 license; see `app/cap/core/LICENSE` and `app/static/cap/LICENSE`.

- capjs-core 0.1.6: unmodified upstream source from npm, with proof-of-work and browser instrumentation. Runtime instrumentation uses level 1; optional obfuscator and esbuild packages are not installed.
- cap-widget 0.1.58: upstream minified browser component with a small documented iframe transport adaptation for Portello CSP isolation; challenge generation and validation are unchanged.
- @cap.js/wasm 0.0.8: browser SHA-256 and HashWX solver assets, bundled locally.
- Node.js 24.22.1: runtime included by the Docker image; upstream licence is retained at `/usr/local/share/licenses/node/LICENSE`.
- Service logos identify their respective applications. Tracearr and Tdarr images originate from their official repositories and are not recolored.

Cap sources: https://github.com/tiagozip/cap
Tracearr logo: https://github.com/connorgallopo/Tracearr/blob/main/apps/web/public/logo-transparent.png
Tdarr logo: https://github.com/HaveAGitGat/Tdarr/blob/master/assets/tdarr-logo.png

Portello updates the existing Cap iframe adaptation message identifier from gatearr:cap-run to portello:cap-run; the upstream Apache licence remains unchanged.

## Provisional Portello logo

The default logo is a recoloured adaptation of Sergey Yakovenko's Portal logo (https://dribbble.com/shots/6677498-Portal-logo), selected by the project maintainer pending permission. It is not covered by this repository's MIT code licence. Reuse permission has not yet been confirmed; replace or obtain permission before distributing it as licensed project artwork.
