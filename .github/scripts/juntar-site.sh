#!/usr/bin/env bash
# O SITE PUBLICADO: os ficheiros do repositório, tal como estão, copiados para a pasta dada. Corre no CI, no
# passo «Juntar o site» do .github/workflows/publicar.yml. Uso: bash .github/scripts/juntar-site.sh _site
#
# Não há gerador nem Jekyll (o .nojekyll já o desligava no GitHub Pages): o site é o index.html, as páginas
# de legal/, o assets/, o data/*.json que o app.js lê (o data/_dimensoes.json também), o catalogo.pdf, os
# sitemaps, o robots.txt, o favicon.ico, o CNAME e o 404.html. Fica de fora o que não é do site e o GitHub
# Pages servia na mesma: tudo o que começa por «.» (o .github, o .pages.yml, o .legal-comum.json…), o que
# começa por «_» na raiz, a documentação (README, GUIA-BACKOFFICE e qualquer .md), a biblioteca legal-comum/
# (só o .github/legal.mjs a lê) e, se um dia aparecerem, scripts/, node_modules/ e package*.json.
# Só entram os ficheiros que o git conhece (git ls-files): nada que esteja por gravar numa cópia local.
set -euo pipefail
DEST="${1:?uso: bash .github/scripts/juntar-site.sh <pasta>}"
test ! -e "$DEST" || { echo "::error title=Publicação::${DEST} já existe."; exit 1; }
case "$DEST" in /*) ;; *) DEST="$PWD/$DEST" ;; esac
cd "$(git rev-parse --show-toplevel)"

FORA='(^|/)\.|^_|(^|/)README[^/]*$|\.md$|^(legal-comum|scripts|node_modules)/|(^|/)package(-lock)?\.json$'
mkdir -p "$DEST"
git -c core.quotepath=off ls-files | LC_ALL=C grep -vE "$FORA" | while IFS= read -r f; do
  mkdir -p "$DEST/$(dirname "$f")"
  cp "$f" "$DEST/$f"
done
# As fotografias vão TODAS, também as que nenhuma página usa: o painel do Vitor mostra a biblioteca dele a partir do site
# (sem elas, «Escolher da biblioteca» ficava com quadrados vazios).
echo "o site: $(find "$DEST" -type f | wc -l | tr -d ' ') ficheiros"
