#!/usr/bin/env python3
"""plano.py — a conta do treino antes de ligar a GPU.

  python3 plano.py                                       o treino padrão do G1 no plano (4096 robôs, 10.001 iterações)
  python3 plano.py --robos 64 --iteracoes 5              o teste de fumaça
  python3 plano.py --passos-por-segundo 40000            com a velocidade QUE VOCÊ MEDIU (linha "Steps per second")

O kit não inventa tempo de treino: sem a sua medida, ele não estima horas.
"""
import argparse
import sys

from comum import PASSOS_POR_ITERACAO, SEGUNDOS_POR_PASSO, num


def conta(robos, iteracoes, intervalo=100):
    passos = robos * PASSOS_POR_ITERACAO * iteracoes
    vida = passos * SEGUNDOS_POR_PASSO
    salvos = len({i for i in range(iteracoes) if i % intervalo == 0} | {iteracoes - 1})
    return passos, vida, salvos


def main():
    p = argparse.ArgumentParser(description="a conta do treino antes de ligar a GPU")
    p.add_argument("--robos", type=int, default=4096)
    p.add_argument("--iteracoes", type=int, default=10001)
    p.add_argument("--intervalo", type=int, default=100, help="de quantas em quantas iterações salva")
    p.add_argument("--passos-por-segundo", type=float, help="o que a SUA máquina mediu")
    a = p.parse_args()
    if min(a.robos, a.iteracoes, a.intervalo) < 1:
        sys.exit("NÃO: robôs, iterações e intervalo têm de ser 1 ou mais")
    passos, vida, salvos = conta(a.robos, a.iteracoes, a.intervalo)
    print(f"robôs em paralelo     {num(a.robos, 0)}")
    print(f"passos por iteração   {num(a.robos * PASSOS_POR_ITERACAO, 0)}")
    print(f"passos no treino      {num(passos, 0)}")
    if vida >= 86400:
        print(f"vida simulada         {num(vida / 86400, 1)} dias de um robô só")
    else:
        print(f"vida simulada         {num(vida / 60, 1)} min de um robô só")
    print(f"checkpoints salvos    {salvos}, o último é model_{a.iteracoes - 1}.pt")
    if a.passos_por_segundo is not None:
        if a.passos_por_segundo <= 0:
            sys.exit("NÃO: passos por segundo tem de ser maior que zero")
        print(f"tempo na sua máquina  {num(passos / a.passos_por_segundo / 3600, 1)} h, se a velocidade medida se mantiver")
    else:
        print("tempo na sua máquina  sem medida: rode a fumaça antes")
    print("OK: plano calculado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
