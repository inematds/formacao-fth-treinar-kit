#!/usr/bin/env python3
"""movimento.py — confere (ou cria) um movimento para o G1 imitar.

  python3 movimento.py gerar ~/fth5/aceno.csv            cria um aceno sintético, seu, sem licença de terceiro
  python3 movimento.py conferir ~/fth5/aceno.csv --fps 30

Formato que o scripts/csv_to_npz.py do unitree_rl_mjlab 9a8e131 lê: uma linha por quadro, 36 números separados
por vírgula = posição da pelve (x, y, z), rotação em quatérnio (x, y, z, w) e as 29 juntas do G1, em radianos.
O aceno é cinemático: ninguém simulou se o robô aguenta. Quem descobre isso é o treino.
"""
import argparse
import math
import sys
from pathlib import Path

JUNTAS = ("left_hip_pitch left_hip_roll left_hip_yaw left_knee left_ankle_pitch left_ankle_roll "
          "right_hip_pitch right_hip_roll right_hip_yaw right_knee right_ankle_pitch right_ankle_roll "
          "waist_yaw waist_roll waist_pitch "
          "left_shoulder_pitch left_shoulder_roll left_shoulder_yaw left_elbow left_wrist_roll left_wrist_pitch left_wrist_yaw "
          "right_shoulder_pitch right_shoulder_roll right_shoulder_yaw right_elbow right_wrist_roll right_wrist_pitch "
          "right_wrist_yaw").split()
COLUNAS = 7 + len(JUNTAS)
# postura de partida: default_joint_pos de deploy/robots/g1/config/policy/velocity/v0/params/deploy.yaml
PARADO = [-0.1, 0, 0, 0.3, -0.2, 0, -0.1, 0, 0, 0.3, -0.2, 0, 0, 0, 0,
          0.35, 0.18, 0, 0.87, 0, 0, 0, 0.35, -0.18, 0, 0.87, 0, 0, 0]
SALTO_MAXIMO = 45.0      # rad/s entre dois quadros (regra do kit): o clipe de dança que a Unitree publica chega a 33


def aceno(segundos=6.0, fps=30, altura=0.78):
    quadros, j = [], {n: i for i, n in enumerate(JUNTAS)}
    for k in range(int(segundos * fps) + 1):
        t = k / fps
        sobe = 0.5 - 0.5 * math.cos(math.pi * min(1.0, t / 1.5))             # braço sobe em 1,5 s
        desce = 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, t - (segundos - 1.5)) / 1.5))
        braco = sobe * (1 - desce)
        q = list(PARADO)
        q[j["right_shoulder_pitch"]] += braco * -1.2
        q[j["right_shoulder_roll"]] += braco * -0.9
        q[j["right_elbow"]] += braco * -0.4
        q[j["right_shoulder_yaw"]] += braco * 0.35 * math.sin(2 * math.pi * 1.2 * t)
        quadros.append([0.0, 0.0, altura, 0.0, 0.0, 0.0, 1.0] + q)
    return quadros


def ler(arquivo):
    quadros = []
    for n, linha in enumerate(Path(arquivo).read_text(encoding="utf-8").splitlines(), 1):
        if not linha.strip():
            continue
        try:
            quadros.append([float(x) for x in linha.split(",")])
        except ValueError:
            raise SystemExit(f"NÃO: a linha {n} tem texto; o arquivo é só de números, sem cabeçalho")
    return quadros


def conferir(quadros, fps):
    erros = []
    if len(quadros) < 2:
        return ["menos de 2 quadros"], 0.0, ("", 0.0)
    ruins = [i for i, q in enumerate(quadros, 1) if len(q) != COLUNAS]
    if ruins:
        return [f"a linha {ruins[0]} tem {len(quadros[ruins[0] - 1])} números; o G1 de 29 juntas pede {COLUNAS}"], 0.0, ("", 0.0)
    if any(not math.isfinite(x) for q in quadros for x in q):
        erros.append("há valor vazio ou infinito (nan/inf)")
    pior = max(abs(math.sqrt(sum(x * x for x in q[3:7])) - 1) for q in quadros)
    if not pior < 0.02:
        erros.append("a rotação da pelve não é um quatérnio unitário: confira a ordem das colunas")
    if quadros[0][2] > 5:
        erros.append(f"pelve a {quadros[0][2]:.0f} de altura: parece centímetro; o arquivo pede metro")
    if max(abs(x) for q in quadros for x in q[7:]) > 6.3:
        erros.append("junta acima de 6,3: parece grau; o arquivo pede radiano")
    nome, rapido = "", 0.0
    for a, b in zip(quadros, quadros[1:]):
        for i, n in enumerate(JUNTAS):
            v = abs(b[7 + i] - a[7 + i]) * fps
            if v > rapido:
                nome, rapido = n, v
    if rapido > SALTO_MAXIMO:
        erros.append(f"{nome} salta a {rapido:.0f} rad/s: fps errado?")
    return erros, (len(quadros) - 1) / fps, (nome, rapido)


def main():
    p = argparse.ArgumentParser(description="confere ou cria um movimento para o G1")
    s = p.add_subparsers(dest="o_que", required=True)
    g = s.add_parser("gerar")
    g.add_argument("arquivo")
    g.add_argument("--segundos", type=float, default=6.0)
    c = s.add_parser("conferir")
    c.add_argument("arquivo")
    c.add_argument("--fps", type=float, default=30)
    a = p.parse_args()
    arq = Path(a.arquivo).expanduser()
    if a.o_que == "gerar":
        if a.segundos < 4:
            sys.exit("NÃO: o aceno precisa de 4 segundos ou mais")
        arq.parent.mkdir(parents=True, exist_ok=True)
        qs = aceno(a.segundos)
        arq.write_text("\n".join(",".join(f"{x:.6f}" for x in q) for q in qs) + "\n", encoding="utf-8")
        print(f"OK: aceno gravado, {len(qs)} quadros a 30 por segundo")
        return 0
    if not arq.exists():
        sys.exit(f"NÃO: não achei {a.arquivo}")
    if a.fps <= 0:
        sys.exit("NÃO: o fps tem de ser maior que zero")
    qs = ler(arq)
    erros, dur, (nome, v) = conferir(qs, a.fps)
    for e in erros:
        print(f"erro: {e}")
    if erros:
        print(f"NÃO: {len(erros)} problema(s) antes de treinar")
        return 1
    print(f"{len(qs)} quadros · {f'{dur:.1f}'.replace('.', ',')} s")
    print(f"junta mais rápida: {nome}, {f'{v:.1f}'.replace('.', ',')} rad/s")
    print("OK: movimento pronto para o csv_to_npz.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
