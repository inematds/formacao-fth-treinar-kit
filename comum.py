"""comum.py — o que as ferramentas do kit dividem: ler uma corrida (a pasta que o treino grava).

Só biblioteca padrão. O leitor entende o arquivo de eventos do TensorBoard que o rsl_rl 5.4.2 grava
(torch SummaryWriter: escalares em `simple_value`), sem precisar de TensorBoard nem de torch.
"""
import re
import struct
from pathlib import Path

PASSOS_POR_ITERACAO = 24      # num_steps_per_env do G1 (src/tasks/velocity/config/g1/rl_cfg.py)
SEGUNDOS_POR_PASSO = 0.02     # timestep 0,005 s x decimation 4 (velocity_env_cfg.py)
MARCA_FABRICADO = "FABRICADO.txt"


def num(v, casas=2):
    """número com vírgula e ponto de milhar, como se lê em português"""
    t = f"{v:,.{casas}f}"
    return t.replace(",", "_").replace(".", ",").replace("_", ".")


# ---------------------------------------------------------------- arquivo de eventos
def _varint(b, i):
    n = desl = 0
    while True:
        c = b[i]
        i += 1
        n |= (c & 0x7F) << desl
        if c < 0x80:
            return n, i
        desl += 7


def _campos(b):
    """(número do campo, valor) de uma mensagem protobuf"""
    i = 0
    while i < len(b):
        chave, i = _varint(b, i)
        campo, tipo = chave >> 3, chave & 7
        if tipo == 0:
            v, i = _varint(b, i)
        elif tipo == 1:
            v, i = b[i:i + 8], i + 8
        elif tipo == 2:
            n, i = _varint(b, i)
            v, i = b[i:i + n], i + n
        elif tipo == 5:
            v, i = b[i:i + 4], i + 4
        else:
            raise ValueError(f"tipo protobuf {tipo} inesperado")
        yield campo, v


def ler_eventos(arquivo):
    """{etiqueta: [(iteração, valor), …]} de um events.out.tfevents.*"""
    curvas, b, i = {}, Path(arquivo).read_bytes(), 0
    while i + 12 <= len(b):
        n = struct.unpack("<Q", b[i:i + 8])[0]
        dado = b[i + 12:i + 12 + n]
        if len(dado) < n:          # treino interrompido no meio de uma gravação
            break
        i += 12 + n + 4
        passo, resumo = 0, None
        for campo, v in _campos(dado):
            if campo == 2:
                passo = v
            elif campo == 5:
                resumo = v
        for campo, valor in _campos(resumo or b""):
            if campo != 1:
                continue
            etiqueta = escalar = None
            for c, v in _campos(valor):
                if c == 1:
                    etiqueta = v.decode("utf-8", "replace")
                elif c == 2:
                    escalar = struct.unpack("<f", v)[0]
            if etiqueta and escalar is not None:
                curvas.setdefault(etiqueta, []).append((passo, escalar))
    return curvas


def curvas_da(corrida):
    curvas = {}
    for arq in sorted(Path(corrida).glob("events.out.tfevents.*")):
        for k, v in ler_eventos(arq).items():
            curvas.setdefault(k, []).extend(v)
    return {k: sorted(v) for k, v in curvas.items()}


# ---------------------------------------------------------------- pasta da corrida
def modelos(corrida):
    """checkpoints em ordem de iteração: [(iteração, caminho), …]"""
    achados = []
    for p in Path(corrida).glob("model_*.pt"):
        m = re.fullmatch(r"model_(\d+)\.pt", p.name)
        if m:
            achados.append((int(m.group(1)), p))
    return sorted(achados)


def aviso_fabricado(corrida):
    if (Path(corrida) / MARCA_FABRICADO).exists():
        print("(FABRICADA para ensaio: não veio de um treino)")


def abrir_corrida(caminho):
    p = Path(caminho).expanduser()
    if not p.is_dir():
        raise SystemExit(f"NÃO: não achei a pasta da corrida: {caminho}")
    return p


def ler_yaml_simples(arquivo):
    """{caminho.pontuado: valor} do YAML que o mjlab grava em params/ (yaml.dump, uma chave por linha).

    Não é um leitor geral de YAML: serve para comparar duas corridas chave por chave.
    """
    plano, pilha, conta = {}, [], {}
    for linha in Path(arquivo).read_text(encoding="utf-8").splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        recuo = len(linha) - len(linha.lstrip(" "))
        texto = linha.strip()
        while pilha and (pilha[-1][0] > recuo or (pilha[-1][0] == recuo and not texto.startswith("- "))):
            pilha.pop()
        if texto == "-" or texto.startswith("- "):
            pai = ".".join(n for _, n in pilha)
            conta[pai] = conta.get(pai, -1) + 1
            nome, resto = str(conta[pai]), texto[1:].strip()
            m = re.match(r"([^\s:'\"!][^:]*):(?:\s+(.*))?$", resto)
            if m and not resto.startswith("!!"):
                base = f"{pai}.{nome}" if pai else nome
                pilha = pilha + [(recuo + 1, nome)]
                plano[f"{base}.{m.group(1)}"] = (m.group(2) or "").strip()
                pilha.append((recuo + 2, m.group(1)))
            else:
                plano[f"{pai}.{nome}" if pai else nome] = resto
            continue
        m = re.match(r"('[^']*'|\"[^\"]*\"|[^:]+):(?:\s+(.*))?$", texto)
        if not m:                                   # continuação de um valor longo
            continue
        nome = m.group(1).strip("'\"")
        pilha.append((recuo, nome))
        caminho = ".".join(n for _, n in pilha)
        conta.pop(caminho, None)
        plano[caminho] = (m.group(2) or "").strip()
    return plano


def desenho(valores, largura=24):
    """a curva numa linha de texto"""
    if not valores:
        return ""
    blocos = "▁▂▃▄▅▆▇█"
    largura = min(largura, len(valores))
    pontos = []
    for k in range(largura):
        a, b = k * len(valores) // largura, max(k * len(valores) // largura + 1, (k + 1) * len(valores) // largura)
        pontos.append(sum(valores[a:b]) / (b - a))
    lo, hi = min(pontos), max(pontos)
    if hi - lo < 1e-9:
        return blocos[0] * largura
    return "".join(blocos[int((p - lo) / (hi - lo) * 7 + 0.5)] for p in pontos)
