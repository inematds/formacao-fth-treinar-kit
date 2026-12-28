#!/usr/bin/env python3
"""ficha.py — a política está pronta para alguém confiar nela?

  python3 ficha.py modelo ~/fth5/ficha.json                 grava uma ficha vazia para você preencher
  python3 ficha.py conferir exemplos/fichas/completa.json   cobra a prova

A ficha pede: robo, tarefa, versao_do_treinador, corrida (pasta), dado (nome, licenca, credito), prova no simulador
(episodios, sementes, quedas, empurrao), prova no segundo simulador (qual, episodios, quedas), limites e robo_real.
Sai 0 se aprova. O kit confere se a prova foi declarada e é coerente; não refaz a prova.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from comum import MARCA_FABRICADO

MODELO = {
    "robo": "", "tarefa": "", "versao_do_treinador": "", "corrida": "",
    "dado": {"nome": "nenhum", "licenca": "", "credito": ""},
    "prova_sim": {"episodios": 0, "sementes": [], "quedas": None, "empurrao": None},
    "prova_segundo_sim": {"qual": "", "episodios": 0, "quedas": None},
    "limites": [], "robo_real": False,
}


def inteiro(v):
    return isinstance(v, int) and not isinstance(v, bool)


def conferir(f, base):
    erros = []
    for k in ("robo", "tarefa", "versao_do_treinador", "corrida"):
        if not str(f.get(k) or "").strip():
            erros.append(f"{k} está vazio")
    pasta = None
    if str(f.get("corrida") or "").strip():
        pasta = Path(f["corrida"]).expanduser()
        if not pasta.is_absolute():
            pasta = base / pasta
        if not (pasta / "policy.onnx").is_file():
            erros.append("policy.onnx na pasta da corrida")
    d = f.get("dado") or {}
    if not str(d.get("nome") or "").strip():
        erros.append("dado.nome está vazio (escreva \"nenhum\" se não usou movimento)")
    elif d["nome"] != "nenhum" and not (d.get("licenca") and d.get("credito")):
        erros.append("o dado de movimento precisa de licenca e credito")
    s = f.get("prova_sim") or {}
    if not inteiro(s.get("episodios")) or s["episodios"] < 20:
        erros.append("prova_sim: menos de 20 episódios")
    if len(set(s.get("sementes") or [])) < 3:
        erros.append("prova_sim: menos de 3 sementes diferentes")
    if s.get("empurrao") is not True:
        erros.append("prova_sim: faltou testar com empurrão")
    g = f.get("prova_segundo_sim") or {}
    if not str(g.get("qual") or "").strip() or not inteiro(g.get("episodios")) or g["episodios"] < 5:
        erros.append("prova_segundo_sim: diga qual simulador e rode 5 episódios ou mais")
    for nome, p in (("prova_sim", s), ("prova_segundo_sim", g)):
        q, n = p.get("quedas"), p.get("episodios")
        if not inteiro(q) or q < 0:
            erros.append(f"{nome}: diga quantas quedas (0 também é resposta)")
        elif inteiro(n) and q > n:
            erros.append(f"{nome}: mais quedas do que episódios")
    if len([x for x in f.get("limites") or [] if len(str(x).split()) >= 4]) < 2:
        erros.append("limites: escreva pelo menos 2 frases do que ela NÃO faz")
    if f.get("robo_real") is not False and not str(f.get("prova_robo_real") or "").strip():
        erros.append("robo_real: só diga true com prova_robo_real (data, lugar e vídeo)")
    return erros, pasta


def main():
    p = argparse.ArgumentParser(description="a política está pronta para alguém confiar nela?")
    s = p.add_subparsers(dest="o_que", required=True)
    for n in ("modelo", "conferir"):
        s.add_parser(n).add_argument("arquivo")
    a = p.parse_args()
    arq = Path(a.arquivo).expanduser()
    if a.o_que == "modelo":
        if arq.exists():
            sys.exit(f"NÃO: {a.arquivo} já existe; não escrevo por cima")
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps(MODELO, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK: ficha vazia em {a.arquivo}")
        return 0
    if not arq.exists():
        sys.exit(f"NÃO: não achei {a.arquivo}")
    try:
        f = json.loads(arq.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"NÃO: a ficha não é um .json válido (linha {e.lineno})")
    erros, pasta = conferir(f, arq.resolve().parent)
    for e in erros:
        print(f"falta: {e}")
    if erros:
        print(f"NÃO: {len(erros)} ponto(s) sem prova")
        return 1
    if (pasta / MARCA_FABRICADO).exists():
        print("(FABRICADA para ensaio: não é um robô de verdade)")
    h = hashlib.sha256((pasta / "policy.onnx").read_bytes()).hexdigest()[:12]
    a1, b1 = f["prova_sim"], f["prova_segundo_sim"]
    print(f"{f['robo']} · {f['tarefa']}\npolicy.onnx {h}")
    print(f"quedas: {a1['quedas']}/{a1['episodios']} no treinador · {b1['quedas']}/{b1['episodios']} em {b1['qual']}")
    print("OK: ficha completa · robô real: " + ("declarado" if f.get("robo_real") else "não testado"))
    print("  o kit leu a ficha; não refez os episódios")
    return 0


if __name__ == "__main__":
    sys.exit(main())
