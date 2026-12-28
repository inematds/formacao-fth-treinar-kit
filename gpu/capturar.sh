#!/usr/bin/env bash
# capturar.sh — roda os blocos de GPU do curso FTH 5 e guarda a saída real em gpu/saidas/<bloco>.txt.
#
#   TREINO_GPU=1 bash gpu/capturar.sh                     # todos, na ordem
#   TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca
#
# O interruptor é TREINO_GPU=1. Sem ele, nada é instalado e nada treina: o script só lista o que falta.
# Os blocos a2c, a4a, a5a e a6a treinam por horas. O a3a abre a janela do robô: feche-a para o script seguir.
set -uo pipefail
G=$(cd "$(dirname "$0")" && pwd)
alvos=("$@"); [ ${#alvos[@]} -eq 0 ] && alvos=($(cd "$G" && ls a*.sh | sed 's/\.sh$//'))
if [ "${TREINO_GPU:-0}" != 1 ]; then
  echo "TREINO_GPU desligado: nada foi instalado e nada treinou. Faltam as saídas de:"
  for b in "${alvos[@]}"; do [ -s "$G/saidas/$b.txt" ] || echo "  $b"; done
  exit 0
fi
python3 "$G/../maquina.py" || { echo "NÃO: esta máquina não atende ao treinador"; exit 1; }
command -v conda >/dev/null || { echo "NÃO: falta o conda; instale o Miniconda (aula 2) e abra outro terminal"; exit 1; }
mkdir -p "$G/saidas"
for b in "${alvos[@]}"; do
  echo "== $b"
  ( cd ~ && bash -e "$G/$b.sh" ) 2>&1 | tee >(sed "s#$HOME#~#g" > "$G/saidas/$b.txt")
  r=${PIPESTATUS[0]}
  [ "$r" = 0 ] || { echo "NÃO: $b saiu com $r; veja gpu/saidas/$b.txt"; exit "$r"; }
done
echo "OK: ${#alvos[@]} bloco(s) capturado(s) em gpu/saidas"
