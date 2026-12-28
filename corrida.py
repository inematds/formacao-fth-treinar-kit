#!/usr/bin/env python3
"""corrida.py — a pasta que o treino gravou está completa?

  python3 corrida.py exemplos/corridas/saudavel
  python3 corrida.py ~/unitree_rl_mjlab/logs/rsl_rl/g1_velocity/2026-12-28_10-00-00

Confere o que o scripts/train.py do unitree_rl_mjlab 9a8e131 grava: params/env.yaml, params/agent.yaml,
events.out.tfevents.*, model_<iteração>.pt e policy.onnx. Não abre os pesos. Sai 0 se está completa.
"""
import argparse
import sys

from comum import abrir_corrida, aviso_fabricado, curvas_da, modelos


def conferir(c):
    ms, faltas, linhas = modelos(c), [], []
    for nome, serve in (("params/env.yaml", "a tarefa exata"), ("params/agent.yaml", "a rede e o PPO"),
                        ("policy.onnx", "a política exportada")):
        tem = (c / nome).is_file()
        linhas.append((nome, "ok" if tem else "falta", serve))
        if not tem:
            faltas.append(nome)
    curvas = curvas_da(c)
    linhas.append(("events.out.tfevents.*", "ok" if curvas else "falta", f"{len(curvas)} curvas" if curvas else "as curvas"))
    if not curvas:
        faltas.append("events.out.tfevents.*")
    linhas.append(("model_*.pt", "ok" if ms else "falta",
                   f"{len(ms)} checkpoints, o último é {ms[-1][1].name}" if ms else "os checkpoints"))
    if not ms:
        faltas.append("model_*.pt")
    return linhas, faltas


def main():
    p = argparse.ArgumentParser(description="a pasta do treino está completa?")
    p.add_argument("corrida")
    a = p.parse_args()
    c = abrir_corrida(a.corrida)
    aviso_fabricado(c)
    linhas, faltas = conferir(c)
    for nome, estado, serve in linhas:
        print(f"{nome:<24}{estado:<7}{serve}")
    if faltas:
        print(f"NÃO: falta {', '.join(faltas)}")
        return 1
    print("OK: corrida completa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
