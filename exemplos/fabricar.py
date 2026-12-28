#!/usr/bin/env python3
"""fabricar.py — cria os exemplos do kit. TUDO aqui é inventado para ensaio: nenhum número veio de um treino.

  python3 exemplos/fabricar.py

O formato é o de verdade: as mesmas pastas, os mesmos nomes de curva e o mesmo arquivo de eventos que o
unitree_rl_mjlab 9a8e131 + rsl_rl 5.4.2 gravam, para as ferramentas do kit lerem os dois do mesmo jeito.
Cada corrida leva um FABRICADO.txt, e o kit avisa na tela quando ele existe.
"""
import json
import math
import random
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from movimento import PARADO  # noqa: E402

AVISO = "Corrida FABRICADA para ensaio por exemplos/fabricar.py. Nenhum numero aqui veio de um treino.\n"
TABELA = []
for _n in range(256):
    _c = _n
    for _ in range(8):
        _c = (_c >> 1) ^ 0x82F63B78 if _c & 1 else _c >> 1
    TABELA.append(_c)


def crc(b):
    c = 0xFFFFFFFF
    for x in b:
        c = TABELA[(c ^ x) & 0xFF] ^ (c >> 8)
    c ^= 0xFFFFFFFF
    return (((c >> 15) | (c << 17)) + 0xA282EAD8) & 0xFFFFFFFF


def varint(n):
    s = b""
    while True:
        s += bytes([(n & 0x7F) | (0x80 if n > 0x7F else 0)])
        n >>= 7
        if not n:
            return s


def registro(dado):
    t = struct.pack("<Q", len(dado))
    return t + struct.pack("<I", crc(t)) + dado + struct.pack("<I", crc(dado))


def escalar(etiqueta, valor, passo):
    e = etiqueta.encode()
    v = b"\x0a" + varint(len(e)) + e + b"\x15" + struct.pack("<f", valor)
    r = b"\x0a" + varint(len(v)) + v
    return registro(b"\x09" + struct.pack("<d", 0.0) + b"\x10" + varint(passo) + b"\x2a" + varint(len(r)) + r)


def eventos(arquivo, curvas):
    b = registro(b"\x09" + struct.pack("<d", 0.0) + b"\x1a\x0dbrain.Event:2")
    for etiqueta, pontos in curvas.items():
        for passo, valor in pontos:
            b += escalar(etiqueta, valor, passo)
    arquivo.write_bytes(b)


ENV = """decimation: 4
episode_length_s: 20.0
events:
  push_robot:
    func: !!python/name:mjlab.envs.mdp.events.push_by_setting_velocity ''
    interval_range_s: !!python/tuple
    - 5.0
    - 6.0
    mode: interval
rewards:
  track_linear_velocity:
    func: !!python/name:src.tasks.velocity.mdp.rewards.track_linear_velocity ''
    params:
      command_name: twist
      std: 0.5
    weight: {linear}
  action_rate_l2:
    func: !!python/name:mjlab.envs.mdp.rewards.action_rate_l2 ''
    params: {{}}
    weight: {suave}
  foot_gait:
    func: !!python/name:src.tasks.velocity.mdp.rewards.feet_gait ''
    params:
      period: 0.6
    weight: {passo}
scene:
  num_envs: 4096
seed: 42
"""
AGENTE = """algorithm:
  entropy_coef: 0.01
  gamma: 0.99
  learning_rate: 0.001
experiment_name: g1_velocity
logger: tensorboard
max_iterations: 1001
num_steps_per_env: 24
run_name: ''
save_interval: 100
seed: 42
"""


def corrida(nome, formas, **pesos):
    d = AQUI / "corridas" / nome
    (d / "params").mkdir(parents=True, exist_ok=True)
    for velho in d.glob("events.out.tfevents.*"):
        velho.unlink()
    sorteio = random.Random(nome)
    curvas = {}
    for etiqueta, (forma, ruido) in formas.items():
        curvas[etiqueta] = [(i, forma(i / 1000) + sorteio.gauss(0, ruido)) for i in range(0, 1001, 10)]
    eventos(d / "events.out.tfevents.0.ensaio", curvas)
    p = {"linear": 1.0, "suave": -0.05, "passo": 0.5, **pesos}
    (d / "params/env.yaml").write_text(ENV.format(**p), encoding="utf-8")
    (d / "params/agent.yaml").write_text(AGENTE, encoding="utf-8")
    for i in range(0, 1001, 100):
        (d / f"model_{i}.pt").write_text(AVISO, encoding="utf-8")
    (d / "policy.onnx").write_text(AVISO, encoding="utf-8")
    (d / "FABRICADO.txt").write_text(AVISO, encoding="utf-8")


def satura(alvo, ritmo, ini=0.0):
    return lambda t: ini + (alvo - ini) * (1 - math.exp(-ritmo * t))


def curvas_boas(teto=30.0, segue=0.80, ritmo=5):
    return {"Train/mean_reward": (satura(teto, ritmo, -5), 0.35),
            "Train/mean_episode_length": (satura(960, 7, 40), 8),
            "Policy/mean_std": (satura(0.35, 3, 1.0), 0.004),
            "Episode_Reward/track_linear_velocity": (satura(segue, ritmo, 0.05), 0.008),
            "Episode_Reward/action_rate_l2": (satura(-0.06, 4, -0.30), 0.003),
            "Episode_Termination/fell_over": (satura(0.4, 6, 60), 0.3)}


def main():
    corrida("saudavel", curvas_boas(ritmo=8))
    corrida("mais-suave", curvas_boas(teto=31.0, segue=0.78, ritmo=8), suave=-0.1)
    corrida("tres-mudancas", curvas_boas(teto=33.0, segue=0.72, ritmo=8), suave=-0.1, passo=1.0, linear=1.5)
    c = curvas_boas()
    c["Train/mean_reward"] = (lambda t: satura(26, 9, -5)(t) if t < 0.6 else 26 - 24 * min(1, (t - 0.6) / 0.15), 0.35)
    c["Train/mean_episode_length"] = (lambda t: satura(900, 8, 40)(t) if t < 0.6 else 900 - 780 * min(1, (t - 0.6) / 0.15), 8)
    c["Episode_Termination/fell_over"] = (lambda t: satura(0.6, 7, 60)(t) if t < 0.6 else 0.6 + 45 * min(1, (t - 0.6) / 0.15), 0.3)
    corrida("colapso", c)
    c = curvas_boas(teto=34)
    c["Episode_Reward/track_linear_velocity"] = (lambda t: 0.62 * math.exp(-((t - 0.25) / 0.2) ** 2) + 0.18, 0.008)
    corrida("atalho", c)

    def grava(caminho, dado):
        p = AQUI / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(dado if isinstance(dado, str) else json.dumps(dado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def gpu(nome, driver, gb):
        return [{"nome": nome, "driver": driver, "memoria_mb": gb * 1024}]
    grava("maquinas/x86-nvidia.json", {"sistema": "Linux", "arquitetura": "x86_64", "python": "3.11.9",
                                       "gpus": gpu("NVIDIA GeForce RTX (exemplo)", "580.95", 16)})
    grava("maquinas/driver-antigo.json", {"sistema": "Linux", "arquitetura": "x86_64", "python": "3.11.9",
                                          "gpus": gpu("NVIDIA GeForce RTX (exemplo)", "535.183", 12)})
    grava("maquinas/notebook-sem-gpu.json", {"sistema": "Windows", "arquitetura": "AMD64", "python": "3.12.3", "gpus": []})
    grava("maquinas/arm-nvidia.json", {"sistema": "Linux", "arquitetura": "aarch64", "python": "3.12.3",
                                       "gpus": gpu("NVIDIA (exemplo ARM)", "580.95", 128)})
    grava("dados/aceno-proprio.json", {"nome": "aceno sintético do kit", "base": "proprio", "uso": "produto",
                                       "quem": "pessoa", "republica_dado": True})
    grava("dados/lafan1-estudo.json", {"nome": "dance1_subject2", "base": "lafan1", "uso": "estudo",
                                       "quem": "pessoa", "republica_dado": False})
    grava("dados/lafan1-produto.json", {"nome": "dance1_subject2", "base": "lafan1", "uso": "produto",
                                        "quem": "empresa", "republica_dado": False})
    grava("dados/bones-pessoa.json", {"nome": "BONES-SEED", "base": "bones-seed", "uso": "estudo",
                                      "quem": "pessoa", "republica_dado": False})
    completa = {
        "robo": "Unitree G1, 29 juntas", "tarefa": "Unitree-G1-Flat", "versao_do_treinador": "unitree_rl_mjlab 9a8e131",
        "corrida": "../corridas/saudavel", "dado": {"nome": "nenhum", "licenca": "", "credito": ""},
        "prova_sim": {"episodios": 30, "sementes": [1, 2, 3], "quedas": 1, "empurrao": True},
        "prova_segundo_sim": {"qual": "unitree_mujoco", "episodios": 10, "quedas": 2},
        "limites": ["não sobe degrau nem escada", "não levanta sozinha depois de cair"], "robo_real": False}
    grava("fichas/completa.json", completa)
    grava("fichas/sem-prova.json", {**completa, "prova_sim": {"episodios": 1, "sementes": [42], "quedas": 0, "empurrao": False},
                                    "prova_segundo_sim": {"qual": "", "episodios": 0, "quedas": None},
                                    "limites": [], "robo_real": True})
    linhas = ["nivel,velocidade,andou", "0,1.0,9.0", "0,0.3,3.5", "1,0.8,2.0", "2,1.0,7.5", "2,0.5,4.5", "3,1.0,1.2",
              "3,0.2,2.4", "4,0.6,5.1", "5,1.0,3.0", "5,0.9,6.8"]
    grava("turma.csv", "\n".join(linhas) + "\n")
    # queda de frente: em pé 0,5 s, tomba em 0,7 s até 88 graus e fica no chão até 4 s
    qs = []
    for k in range(121):
        t = k / 30
        g = math.radians(88) * min(1.0, max(0.0, (t - 0.5) / 0.7)) ** 2
        z = 0.12 + 0.66 * math.cos(g)
        qs.append([0.6 * math.sin(g), 0, z, 0, math.sin(g / 2), 0, math.cos(g / 2)] + PARADO)
    grava("queda.csv", "\n".join(",".join(f"{x:.5f}" for x in q) for q in qs) + "\n")
    print("OK: exemplos fabricados (5 corridas, 4 máquinas, 4 dados, 2 fichas, 1 turma, 1 queda)")


if __name__ == "__main__":
    main()
