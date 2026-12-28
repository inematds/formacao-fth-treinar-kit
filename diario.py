#!/usr/bin/env python3
"""diario.py — uma mudança por vez, com registro.

  python3 diario.py comparar <corrida-base> <corrida-nova>
  python3 diario.py anotar <base> <nova> --hipotese "…" --decisao manter|voltar [--diario ~/fth5/diario.md]

`comparar` lê params/env.yaml e params/agent.yaml das duas corridas e lista o que mudou. Sai 0 com uma mudança só,
1 com nenhuma ou com mais de uma. `anotar` recusa a comparação que não tem uma mudança só.
"""
import argparse
import sys
from pathlib import Path

from comum import MARCA_FABRICADO, abrir_corrida, aviso_fabricado, curvas_da, ler_yaml_simples, num

# mudam sozinhas entre duas corridas iguais: não contam como mudança sua
IGNORAR = ("run_name", "load_run", "load_checkpoint", "resume")
MEDIDAS = [("Train/mean_reward", "recompensa"), ("Train/mean_episode_length", "duração do episódio"),
           ("Episode_Reward/track_linear_velocity", "segue a velocidade"), ("Episode_Termination/fell_over", "quedas")]


def mudancas(a, b):
    fora = []
    for arq in ("env.yaml", "agent.yaml"):
        pa, pb = a / "params" / arq, b / "params" / arq
        for p in (pa, pb):
            if not p.is_file():
                sys.exit(f"NÃO: falta {p}")
        x, y = ler_yaml_simples(pa), ler_yaml_simples(pb)
        for k in sorted(set(x) | set(y)):
            if k.split(".")[-1] in IGNORAR or (arq == "env.yaml" and k == "seed"):   # o train.py copia a semente do agente
                continue
            if x.get(k) != y.get(k):
                fora.append((f"{arq.split('.')[0]}.{k}", x.get(k, "(não existia)"), y.get(k, "(sumiu)")))
    return fora


def fim(curvas, etiqueta):
    v = [y for _, y in curvas.get(etiqueta, [])]
    if not v:
        return None
    n = max(1, len(v) // 10)
    return sum(v[-n:]) / n


def comparar(a, b):
    aviso_fabricado(b if (b / MARCA_FABRICADO).exists() else a)
    ms = mudancas(a, b)
    for k, x, y in ms:
        print(f"mudou  {k}: {x} → {y}")
    ca, cb = curvas_da(a), curvas_da(b)
    for etiqueta, nome in MEDIDAS:
        x, y = fim(ca, etiqueta), fim(cb, etiqueta)
        if x is not None and y is not None:
            print(f"{nome:<20} {num(x):>9} → {num(y):>9}")
    if len(ms) == 1:
        print("OK: uma mudança só (confirme com outra semente)")
        return ms, 0
    print("NÃO: nenhuma mudança nos parâmetros" if not ms else
          f"NÃO: {len(ms)} mudanças juntas; qual delas fez efeito?")
    return ms, 1


def main():
    p = argparse.ArgumentParser(description="uma mudança por vez, com registro")
    s = p.add_subparsers(dest="o_que", required=True)
    for nome in ("comparar", "anotar"):
        q = s.add_parser(nome)
        q.add_argument("base")
        q.add_argument("nova")
        if nome == "anotar":
            q.add_argument("--hipotese", required=True)
            q.add_argument("--decisao", choices=["manter", "voltar"], required=True)
            q.add_argument("--diario", default="~/fth5/diario.md")
    a = p.parse_args()
    base, nova = abrir_corrida(a.base), abrir_corrida(a.nova)
    ms, saida = comparar(base, nova)
    if a.o_que == "comparar" or saida:
        return saida
    if len(a.hipotese.split()) < 5:
        print("NÃO: a hipótese precisa dizer o que você espera e por quê (5 palavras ou mais)")
        return 1
    d = Path(a.diario).expanduser()
    d.parent.mkdir(parents=True, exist_ok=True)
    if not d.exists():
        d.write_text("# Diário de treino\n\n| base | nova | mudança | hipótese | decisão |\n|---|---|---|---|---|\n", encoding="utf-8")
    k, x, y = ms[0]
    with d.open("a", encoding="utf-8") as f:
        f.write(f"| {base.name} | {nova.name} | {k}: {x} → {y} | {a.hipotese.replace('|', '/')} | {a.decisao} |\n")
    print(f"OK: anotado em {a.diario}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
