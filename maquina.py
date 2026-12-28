#!/usr/bin/env python3
"""maquina.py — esta máquina treina um humanoide, ou só acompanha?

  python3 maquina.py                              olha esta máquina
  python3 maquina.py --salvar ~/fth5/maquina.json olha e grava a ficha
  python3 maquina.py --ficha exemplos/maquinas/x86-nvidia.json   julga uma ficha pronta

Não instala nada. Regras lidas em 28/12/2026 no unitree_rl_mjlab 9a8e131 (doc/setup_en.md, setup.py) e no mjlab 1.6.0:
treino em Linux com GPU NVIDIA, driver 550 ou mais novo (recomendado), Python 3.10 a 3.13.
Sai 0 se a máquina treina, 1 se ela só acompanha. Com --salvar, sai 0 quando a ficha foi gravada.
"""
import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

DRIVER_MINIMO = 550


def olhar():
    gpus = []
    if shutil.which("nvidia-smi"):
        try:
            r = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=20)
            for linha in r.stdout.strip().splitlines():
                nome, driver, mem = [x.strip() for x in linha.split(",")][:3]
                gpus.append({"nome": nome, "driver": driver, "memoria_mb": int(mem) if mem.isdigit() else None})
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
    return {"sistema": platform.system(), "arquitetura": platform.machine(),
            "python": platform.python_version(), "gpus": gpus}


def julgar(f):
    """[(item, estado, explicação)]; estado: ok, atencao ou falta"""
    itens = []
    so = f.get("sistema", "?")
    itens.append(("Sistema", "ok" if so == "Linux" else "falta",
                  so if so == "Linux" else f"{so}: o treino pede Linux"))
    arq = f.get("arquitetura", "?")
    if arq in ("x86_64", "AMD64"):
        itens.append(("Processador", "ok", "x86_64"))
    else:
        itens.append(("Processador", "atencao", f"{arq}: fora da lista do mjlab; não confirmado"))
    gpus = f.get("gpus") or []
    if not gpus:
        itens.append(("Placa de vídeo", "falta", "nenhuma NVIDIA encontrada"))
    else:
        g = gpus[0]
        mem = g.get("memoria_mb")
        itens.append(("Placa de vídeo", "ok", g["nome"] + (f", {mem / 1024:.0f} GB" if mem else ", memória não informada")))
        try:
            d = int(str(g.get("driver", "0")).split(".")[0])
        except ValueError:
            d = 0
        itens.append(("Driver", "ok" if d >= DRIVER_MINIMO else "falta",
                      f"{g.get('driver')}" + ("" if d >= DRIVER_MINIMO else f": atualize para {DRIVER_MINIMO} ou mais novo")))
    try:
        v = tuple(int(x) for x in f.get("python", "0.0").split(".")[:2])
    except ValueError:
        v = (0, 0)
    itens.append(("Python", "ok" if (3, 10) <= v <= (3, 13) else "atencao",
                  f.get("python", "?") + ("" if (3, 10) <= v <= (3, 13) else ": crie o ambiente com 3.11 (conda)")))
    return itens


def trilha(itens):
    e = {i: s for i, s, _ in itens}
    if "falta" in e.values():
        return "ACOMPANHAR", "faça as práticas aqui e treine em outra máquina"
    if e["Processador"] == "atencao":
        return "ACOMPANHAR", "há GPU, mas o processador está fora da lista do mjlab"
    return "TREINAR", "esta máquina atende ao que o treinador pede"


def main():
    p = argparse.ArgumentParser(description="esta máquina treina ou só acompanha?")
    p.add_argument("--ficha", help="julga uma ficha .json em vez desta máquina")
    p.add_argument("--salvar", help="grava a ficha desta máquina")
    a = p.parse_args()
    if a.ficha:
        arq = Path(a.ficha).expanduser()
        if not arq.exists():
            sys.exit(f"NÃO: não achei a ficha {a.ficha}")
        f = json.loads(arq.read_text(encoding="utf-8"))
    else:
        f = olhar()
    itens = julgar(f)
    for nome, estado, texto in itens:
        print(f"{nome:<15}{estado:<9}{texto}")
    t, porque = trilha(itens)
    print(f"TRILHA: {t}\n  {porque}")
    if a.salvar:
        d = Path(a.salvar).expanduser()
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text(json.dumps({**f, "trilha": t}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK: ficha gravada em {a.salvar}")
        return 0
    return 0 if t == "TREINAR" else 1


if __name__ == "__main__":
    sys.exit(main())
