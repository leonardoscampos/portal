#!/usr/bin/env bash
# Falha se conteudo de rascunho chegar ao build publicado.
# Comentario HTML (<!-- ... -->) e permitido: nao aparece na pagina.
set -euo pipefail

PADROES='class="draft"|class="todo"|todo-inline|is-empty|\[N\]|\[TÍTULO|\[TITLE|\[sua métrica|\[your metric|A substituir|lorem ipsum|FIXME'
FALHOU=0

echo "→ procurando marcadores de rascunho em docs/"
while IFS= read -r arquivo; do
  # remove comentarios HTML antes de testar
  if perl -0777 -pe 's/<!--.*?-->//gs' "$arquivo" | grep -nEq "$PADROES"; then
    echo "::error file=$arquivo::conteudo de rascunho encontrado"
    perl -0777 -pe 's/<!--.*?-->//gs' "$arquivo" | grep -nE "$PADROES" | head -3 | sed 's/^/    /'
    FALHOU=1
  fi
done < <(find docs -name '*.md')

if [ "$FALHOU" -eq 1 ]; then
  echo
  echo "✗ Deploy bloqueado: há rascunho em docs/."
  echo "  Termine a pagina, ou mova a orientacao para comentario HTML."
  exit 1
fi
echo "✓ nenhum marcador de rascunho"
