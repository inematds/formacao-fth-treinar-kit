#!/usr/bin/env python3
"""licenca.py — posso treinar com este movimento, neste uso?

  python3 licenca.py bases                                    o que já lemos, com link e data
  python3 licenca.py conferir exemplos/dados/lafan1-produto.json

A ficha do dado é um .json com: nome, base (lafan1, bones-seed, proprio ou outra), uso (estudo, pesquisa ou produto),
quem (pessoa, academico ou empresa), receita_abaixo_1mi (só bones-seed), republica_dado (true/false) e, em base "outra",
licenca, link e lida_em. É uma triagem para você não treinar no escuro; não é parecer jurídico: o termo original vence.
Sai 0 se pode, 1 se não pode ou se falta ler.
"""
import argparse
import json
import sys
from pathlib import Path

LIDAS_EM = "28/12/2026"
BASES = {
    "lafan1": ("LAFAN1 (Ubisoft), CC BY-NC-ND 4.0", "https://github.com/ubisoft/ubisoft-laforge-animation-dataset",
               "não comercial, com crédito, sem compartilhar adaptação"),
    "bones-seed": ("BONES-SEED (Bones Studio), licença própria", "https://bones.studio/info/seed-license",
                   "pesquisa acadêmica, ou empresa < US$ 1 mi/ano; não republicar"),
    "proprio": ("Movimento seu", "", "a licença é você quem escolhe"),
}


def julgar(f):
    base, uso, quem = f.get("base"), f.get("uso"), f.get("quem")
    if uso not in ("estudo", "pesquisa", "produto"):
        return False, "campo uso: escreva estudo, pesquisa ou produto", ""
    if quem not in ("pessoa", "academico", "empresa"):
        return False, "campo quem: escreva pessoa, academico ou empresa", ""
    if not isinstance(f.get("republica_dado"), bool):
        return False, "campo republica_dado: escreva true ou false", ""
    if base == "proprio":
        return True, "o movimento é seu", "guarde como ele foi feito"
    if base == "lafan1":
        if uso == "produto":
            return False, "LAFAN1 não permite uso comercial (CC BY-NC-ND 4.0)", ""
        if f["republica_dado"]:
            return False, "o clipe convertido é material adaptado; LAFAN1 não deixa republicar", ""
        return True, "uso não comercial, sem republicar o movimento convertido", "crédito: LAFAN1, Ubisoft La Forge"
    if base == "bones-seed":
        if f["republica_dado"]:
            return False, "BONES-SEED não pode ser republicado, nem em parte", ""
        if quem == "pessoa":
            return False, "a licença do BONES-SEED não lista pessoa física", ""
        if quem == "academico" and uso == "produto":
            return False, "o perfil acadêmico do BONES-SEED é só pesquisa não comercial", ""
        if quem == "empresa" and f.get("receita_abaixo_1mi") is not True:
            return False, "empresa precisa ter receita bruta abaixo de US$ 1 milhão/ano (receita_abaixo_1mi)", ""
        return True, "perfil aceito pela licença do BONES-SEED", "crédito: Motion Data by Bones Studio, com link para bones.studio"
    if base == "outra":
        falta = [k for k in ("licenca", "link", "lida_em") if not str(f.get(k, "")).strip()]
        if falta:
            return False, f"base que o kit não conhece: leia a licença e preencha {', '.join(falta)}", ""
        if f.get("permite") is not True:
            return False, "depois de ler, escreva \"permite\": true só se este uso está liberado", ""
        return True, f"você leu e declarou: {f['licenca']}", "guarde uma cópia do termo com a data"
    return False, "campo base: escreva lafan1, bones-seed, proprio ou outra", ""


def main():
    p = argparse.ArgumentParser(description="posso treinar com este movimento?")
    s = p.add_subparsers(dest="o_que", required=True)
    s.add_parser("bases")
    c = s.add_parser("conferir")
    c.add_argument("ficha")
    a = p.parse_args()
    if a.o_que == "bases":
        print(f"licenças lidas em {LIDAS_EM}")
        for k, (nome, link, resumo) in BASES.items():
            print(f"{k}: {nome}\n  {resumo}" + (f"\n  {link}" if link else ""))
        return 0
    arq = Path(a.ficha).expanduser()
    if not arq.exists():
        sys.exit(f"NÃO: não achei a ficha {a.ficha}")
    try:
        f = json.loads(arq.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"NÃO: a ficha não é um .json válido (linha {e.lineno})")
    pode, porque, credito = julgar(f)
    print(f"dado: {f.get('nome', '(sem nome)')} · uso: {f.get('uso')} · quem: {f.get('quem')}")
    print(f"{'OK: pode treinar ·' if pode else 'NÃO:'} {porque}")
    if credito:
        print(credito)
    return 0 if pode else 1


if __name__ == "__main__":
    sys.exit(main())
