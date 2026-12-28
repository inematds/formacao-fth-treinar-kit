#!/usr/bin/env python3
"""curvas.py — lê as curvas de uma corrida no terminal e diz o que olhar primeiro.

  python3 curvas.py exemplos/corridas/saudavel
  python3 curvas.py <corrida> --lista                       todas as curvas gravadas
  python3 curvas.py <corrida> --curva Curriculum/terrain_levels

O veredito é uma triagem por regra simples, não uma prova: quem decide é o vídeo do robô (scripts/play.py).
  COLAPSO    a recompensa caiu mais de 30 % do que já tinha ganhado
  ATALHO     a recompensa subiu, mas o robô segue PIOR o comando de velocidade
  PLATÔ      no último terço a recompensa quase não mudou
  SUBINDO    ainda está ganhando: pode valer continuar
Sai 0 em SUBINDO ou PLATÔ, 1 em COLAPSO ou ATALHO.
"""
import argparse
import sys

from comum import abrir_corrida, aviso_fabricado, curvas_da, desenho, num

PRINCIPAIS = [
    ("Train/mean_reward", "recompensa"),
    ("Train/mean_episode_length", "duração do episódio"),
    ("Policy/mean_std", "exploração (std)"),
    ("Episode_Reward/track_linear_velocity", "segue a velocidade"),
    ("Episode_Termination/fell_over", "quedas"),
]


def media(v):
    return sum(v) / len(v)


def bordas(pontos):
    """média do primeiro décimo, do pico (média móvel) e do último décimo"""
    v = [y for _, y in pontos]
    n = max(1, len(v) // 10)
    moveis = [media(v[i:i + n]) for i in range(0, len(v) - n + 1)]
    return media(v[:n]), max(moveis), media(v[-n:]), moveis


def julgar(curvas):
    r = curvas.get("Train/mean_reward")
    if not r or len(r) < 10:
        return "SEM DADOS", "menos de 10 pontos de recompensa: deixe treinar mais"
    ini, pico, fim, moveis = bordas(r)
    ganho = pico - ini
    if ganho > 0 and (pico - fim) > 0.3 * ganho:
        k = moveis.index(pico)
        return "COLAPSO", f"melhor trecho perto da iteração {r[k][0]}: volte para lá"
    seg = curvas.get("Episode_Reward/track_linear_velocity")
    if seg and len(seg) >= 10 and fim > ini:
        _, pico_s, fim_s, _ = bordas(seg)
        if fim_s < 0.7 * pico_s:
            return "ATALHO", "a soma subiu e seguir a velocidade caiu: veja o vídeo"
    terco = [y for _, y in r[-max(2, len(r) // 3):]]
    meio = len(terco) // 2
    if abs(media(terco[meio:]) - media(terco[:meio])) < 0.03 * max(abs(ganho), 1e-9):
        return "PLATÔ", "parou de ganhar: mude UMA coisa, não treine mais"
    return "SUBINDO", "ainda ganha no último terço: pode valer continuar"


def main():
    p = argparse.ArgumentParser(description="lê as curvas de uma corrida")
    p.add_argument("corrida")
    p.add_argument("--lista", action="store_true")
    p.add_argument("--curva")
    a = p.parse_args()
    c = abrir_corrida(a.corrida)
    aviso_fabricado(c)
    curvas = curvas_da(c)
    if not curvas:
        sys.exit("NÃO: nenhuma curva: falta o events.out.tfevents.* nesta pasta")
    if a.lista:
        for k in sorted(curvas):
            print(f"{k}  ({len(curvas[k])} pontos)")
        return 0
    mostra = [(a.curva, a.curva.split("/")[-1][:18])] if a.curva else PRINCIPAIS
    for etiqueta, nome in mostra:
        if etiqueta not in curvas:
            if a.curva:
                sys.exit(f"NÃO: não existe a curva {a.curva}; veja os nomes com --lista")
            continue
        v = [y for _, y in curvas[etiqueta]]
        n = max(1, len(v) // 10)
        print(f"{nome:<19}{num(media(v[:n])):>7} → {num(media(v[-n:])):<6}  {desenho(v, 18)}")
    if a.curva:
        return 0
    veredito, porque = julgar(curvas)
    print(f"VEREDITO: {veredito}\n  {porque}")
    return 0 if veredito in ("SUBINDO", "PLATÔ") else 1


if __name__ == "__main__":
    sys.exit(main())
