#!/usr/bin/env python3
"""terreno.py — a regra que decide se o robô vai para um chão mais difícil.

  python3 terreno.py regra --velocidade 0.3 --andou 3.5
  python3 terreno.py tabela                       o que cada nível tem de degrau
  python3 terreno.py turma exemplos/turma.csv     aplica a regra a vários robôs (nivel,velocidade,andou)

A regra é a do terrain_levels_vel (src/tasks/velocity/mdp/curriculums.py, unitree_rl_mjlab 9a8e131) com o
ROUGH_TERRAINS_CFG do mjlab 1.6.0: blocos de 8 m, 10 níveis, episódio de 20 s, degrau de 0 a 10 cm.
"""
import argparse
import csv
import sys
from pathlib import Path

BLOCO = 8.0
EPISODIO = 20.0
NIVEIS = 10
DEGRAU = (0.0, 0.10)


def regra(velocidade, andou):
    """+1 sobe, 0 fica, -1 desce"""
    if andou > BLOCO / 2:
        return 1
    return -1 if andou < velocidade * EPISODIO * 0.5 else 0


def degrau_cm(nivel):
    return 100 * (DEGRAU[0] + (DEGRAU[1] - DEGRAU[0]) * nivel / (NIVEIS - 1))


def v(x, casas=1):
    return f"{x:.{casas}f}".replace(".", ",")


def main():
    p = argparse.ArgumentParser(description="a regra do currículo de terreno")
    s = p.add_subparsers(dest="o_que", required=True)
    r = s.add_parser("regra")
    r.add_argument("--velocidade", type=float, required=True, help="velocidade pedida, em m/s")
    r.add_argument("--andou", type=float, required=True, help="distância do ponto de partida, em metros")
    s.add_parser("tabela")
    t = s.add_parser("turma")
    t.add_argument("arquivo")
    a = p.parse_args()
    if a.o_que == "tabela":
        for n in range(NIVEIS):
            print(f"nível {n}  degrau de {v(degrau_cm(n)):>4} cm  {'█' * round(degrau_cm(n))}")
        return 0
    if a.o_que == "regra":
        if a.velocidade < 0 or a.andou < 0:
            sys.exit("NÃO: velocidade e distância não podem ser negativas")
        d = regra(a.velocidade, a.andou)
        print(f"sobe com mais de {v(BLOCO / 2)} m · desce com menos de {v(a.velocidade * EPISODIO * 0.5)} m")
        print({1: "SOBE de nível", 0: "FICA no nível", -1: "DESCE de nível"}[d])
        return 0
    arq = Path(a.arquivo).expanduser()
    if not arq.exists():
        sys.exit(f"NÃO: não achei {a.arquivo}")
    antes, depois, conta = [], [], {1: 0, 0: 0, -1: 0}
    with arq.open(encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            try:
                n, vel, dist = int(linha["nivel"]), float(linha["velocidade"]), float(linha["andou"])
            except (KeyError, TypeError, ValueError):
                sys.exit("NÃO: o arquivo pede as colunas nivel,velocidade,andou, com números")
            d = regra(vel, dist)
            conta[d] += 1
            antes.append(n)
            # quem passa do último nível é sorteado de novo no treino; aqui fica no topo, para a conta não variar
            depois.append(min(NIVEIS - 1, max(0, n + d)))
    if not antes:
        sys.exit("NÃO: nenhum robô no arquivo")
    print(f"{len(antes)} robôs · sobem {conta[1]} · ficam {conta[0]} · descem {conta[-1]}")
    print(f"nível médio: {v(sum(antes) / len(antes), 2)} → {v(sum(depois) / len(depois), 2)}")
    print("OK: turma calculada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
