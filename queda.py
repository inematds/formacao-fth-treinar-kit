#!/usr/bin/env python3
"""queda.py — em que quadro o treino desiste do robô que cai?

  python3 queda.py exemplos/queda.csv                 limite de 70 graus, o da tarefa de andar
  python3 queda.py exemplos/queda.csv --limite 180    como se a tarefa deixasse o robô no chão

O arquivo é o mesmo do movimento.py (36 números por quadro). A inclinação é o ângulo entre o "para cima" do robô e o
do mundo, como em bad_orientation (mjlab 1.6.0, envs/mdp/terminations.py). O limite de 70 graus está no fell_over de
src/tasks/velocity/velocity_env_cfg.py (unitree_rl_mjlab 9a8e131).
"""
import argparse
import math
import sys
from pathlib import Path

from movimento import COLUNAS, ler


def inclinacao(q):
    """graus entre o eixo vertical do corpo e o do mundo, a partir do quatérnio x, y, z, w"""
    x, y = q[3], q[4]
    return math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (x * x + y * y)))))


def main():
    p = argparse.ArgumentParser(description="em que quadro o treino desiste do robô que cai")
    p.add_argument("arquivo")
    p.add_argument("--limite", type=float, default=70.0, help="graus")
    p.add_argument("--fps", type=float, default=30)
    a = p.parse_args()
    arq = Path(a.arquivo).expanduser()
    if not arq.exists():
        sys.exit(f"NÃO: não achei {a.arquivo}")
    if a.fps <= 0:
        sys.exit("NÃO: o fps tem de ser maior que zero")
    qs = ler(arq)
    if not qs or any(len(q) != COLUNAS for q in qs):
        sys.exit(f"NÃO: o arquivo pede {COLUNAS} números por linha")
    graus = [inclinacao(q) for q in qs]
    total = (len(qs) - 1) / a.fps
    print(f"{len(qs)} quadros · inclinação de {graus[0]:.0f} a {max(graus):.0f} graus")
    passou = next((i for i, g in enumerate(graus) if g > a.limite), None)
    if passou is None:
        print(f"EPISÓDIO SEGUE: nunca passou de {a.limite:.0f} graus")
        print(f"o robô vive os {f'{total:.1f}'.replace('.', ',')} s, até no chão")
        return 0
    t = passou / a.fps
    print(f"EPISÓDIO ACABA no quadro {passou + 1} ({f'{t:.2f}'.replace('.', ',')} s), ao passar de {a.limite:.0f} graus")
    print(f"os {f'{total - t:.2f}'.replace('.', ',')} s seguintes, no chão, ele nunca treina")
    return 0


if __name__ == "__main__":
    sys.exit(main())
