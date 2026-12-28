# PLAYBOOK: Treino com Prova, da pasta vazia ao kit funcionando

Guia: https://inematds.github.io/formacao-fth-treinar-kit/guia/ · Kit pronto: https://github.com/inematds/formacao-fth-treinar-kit · Curso: https://inematds.github.io/formacao-fth-treinar-v73/

## 1. O que você vai construir

Dez programas em Python que dizem se o seu humanoide aprendeu mesmo no simulador. Eles rodam no terminal, quando você chama, em qualquer computador. O treino é feito por outro programa, o `unitree_rl_mjlab`, numa máquina com placa NVIDIA.

```text
maquina ─> plano ─> [treino na placa NVIDIA] ─> corrida ─> curvas ─> veredito
                          ^                                   │
                          │                                   v
                       diario  <── uma mudança por vez ── ver o robô
                                                              │
   movimento + licenca (se for ensinar um gesto)              v
   terreno + queda (o que o treino cobre e o que não)   avaliar ─> ficha ─> dá para confiar?
```

Palavras que aparecem aqui:

- **política:** o arquivo que o treino produz e que comanda o robô;
- **recompensa:** os pontos que o robô ganha quando acerta;
- **corrida:** a pasta que um treino gravou;
- **checkpoint:** uma cópia da política salva durante o treino (`model_100.pt`, `model_200.pt`…);
- **semente:** o sorteio inicial do treino.

## 2. Antes de começar

- Python 3.10 ou mais novo e Git. Só biblioteca padrão. Custo: zero.
- Testado em Linux com Python 3.12 em 28/12/2026, sem placa de vídeo.
- Para treinar, passo 10: Linux x86_64, placa NVIDIA com driver 550 ou mais novo, e `conda`. **Nós ainda não rodamos essa parte.** Os comandos foram conferidos no código do treinador, na versão `9a8e131`.
- Opcional: Claude Code ou Codex, para escrever os programas com os pedidos deste texto.

## 3. A árvore final

```text
meu-treino/
├── comum.py              # lê a pasta que o treino gravou (eventos, YAML, checkpoints)
├── maquina.py            # a máquina treina ou só acompanha?
├── plano.py              # a conta do treino
├── corrida.py            # a pasta está completa?
├── curvas.py             # platô, colapso, atalho ou subindo
├── diario.py             # uma mudança por vez, com registro
├── movimento.py          # cria e confere um gesto
├── licenca.py            # posso usar este movimento?
├── terreno.py            # a regra que dificulta o chão
├── queda.py              # quando o treino desiste de quem caiu
├── ficha.py              # cobra a prova
├── exemplos/
│   ├── fabricar.py       # cria todos os exemplos, inventados
│   ├── corridas/         # cinco treinos de ensaio
│   ├── maquinas/ dados/ fichas/
│   └── turma.csv queda.csv
├── gpu/                  # roteiros para a máquina com placa NVIDIA
│   ├── a2a…a8a.sh        # um por etapa
│   ├── avaliar.py        # conta quedas com empurrão
│   └── capturar.sh       # roda os roteiros, só com TREINO_GPU=1
└── testes/testar.py      # 13 testes
```

## 4. Passo a passo

Há dois jeitos de fazer cada arquivo: copiar do kit pronto ou pedir para a sua IA e comparar com ele. Por isso o primeiro passo baixa o kit ao lado.

### Passo 1. Prepare as pastas

🧠 Você. O kit pronto fica em `~/formacao-fth-treinar-kit`. O seu fica em `~/meu-treino`.

```sh
git clone https://github.com/inematds/formacao-fth-treinar-kit.git ~/formacao-fth-treinar-kit
mkdir -p ~/meu-treino/{exemplos,gpu,testes} && cd ~/meu-treino && git init -q
K=~/formacao-fth-treinar-kit
```

A variável `K` vale só nesta janela do terminal. Abriu outra? Repita a última linha.

Conferência: `ls` → `exemplos  gpu  testes`

### Passo 2. A máquina treina?

🤖 IA escreve · ⚙️ script confere. Copie com `cp $K/maquina.py .` ou use o pedido:

> Escreva maquina.py em Python, só com a biblioteca padrão. Leia sistema, processador, versão do Python e, pelo nvidia-smi, o nome, o driver e a memória da placa. Julgue cada item como ok, atenção ou falta: o treino pede Linux, x86_64, placa NVIDIA, driver 550 ou mais novo e Python 3.10 a 3.13. Termine com "TRILHA: TREINAR" (saída 0) ou "TRILHA: ACOMPANHAR" (saída 1). Aceite --ficha arquivo.json para julgar uma máquina descrita em arquivo. Não instale nada.

Conferência: `python3 maquina.py` → uma linha por item e `TRILHA: TREINAR` ou `TRILHA: ACOMPANHAR`. As duas respostas estão certas: elas falam da sua máquina.

### Passo 3. Fabrique os exemplos

⚙️ Script. Os exemplos permitem ensaiar sem treinar. O fabricador usa a postura parada do G1, que está em `movimento.py`.

```sh
cp $K/movimento.py . && cp $K/exemplos/fabricar.py exemplos/
python3 exemplos/fabricar.py
```

Conferência: `python3 exemplos/fabricar.py` → `OK: exemplos fabricados (5 corridas, 4 máquinas, 4 dados, 2 fichas, 1 turma, 1 queda)`

Toda corrida inventada leva um `FABRICADO.txt`, e os programas avisam quando ele existe. Mantenha isso: exemplo sem aviso vira resultado falso.

### Passo 4. A conta e a pasta do treino

🤖 IA escreve · ⚙️ script confere. Primeiro o leitor comum, `cp $K/comum.py .` (163 linhas). Ele lê o arquivo de curvas que o treino grava sem instalar o TensorBoard, e lê o YAML com os ajustes. As partes que importam são `ler_eventos`, `ler_yaml_simples` e `aviso_fabricado`.

`plano.py`, inteiro:

```python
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
```

`corrida.py`, inteiro:

```python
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
```

Conferência:

- `python3 plano.py --robos 64 --iteracoes 5` → `passos no treino      7.680` e `OK: plano calculado`
- `python3 corrida.py exemplos/corridas/saudavel` → `OK: corrida completa`

O plano não estima horas sozinho. Ele só calcula o tempo quando você informa `--passos-por-segundo`, com o número que a sua placa mostrou.

### Passo 5. Leia as curvas

🤖 IA escreve · 🧠 você confirma. Copie com `cp $K/curvas.py .` ou use o pedido:

> Escreva curvas.py usando comum.py. Mostre recompensa, duração do episódio, exploração, seguir a velocidade e quedas: média do começo, média do fim e um desenho em uma linha. Dê um veredito, nesta ordem: COLAPSO se a recompensa perdeu mais de 30% do que ganhou; ATALHO se a recompensa subiu e "track_linear_velocity" caiu para menos de 70% do pico; PLATÔ se o último terço quase não mudou; senão SUBINDO. Saída 1 em COLAPSO e ATALHO. Avise quando a corrida for fabricada.

Conferência:

- `python3 curvas.py exemplos/corridas/saudavel` → `VEREDITO: PLATÔ`
- `python3 curvas.py exemplos/corridas/colapso` → `VEREDITO: COLAPSO`
- `python3 curvas.py exemplos/corridas/atalho` → `VEREDITO: ATALHO`

O veredito diz onde olhar. Quem decide é você, vendo o robô no simulador.

### Passo 6. Uma mudança por vez

🤖 IA escreve · 🧠 você decide. Copie com `cp $K/diario.py .` ou use o pedido:

> Escreva diario.py com dois comandos. "comparar base nova" lê params/env.yaml e params/agent.yaml das duas corridas, lista cada valor diferente e mostra quatro medidas antes e depois; sai 0 só com uma mudança. Ignore o que muda sozinho: run_name, load_run, load_checkpoint, resume e a semente repetida no env.yaml. "anotar" exige --hipotese com 5 palavras ou mais e --decisao manter ou voltar, e recusa mais de uma mudança.

Conferência:

- `python3 diario.py comparar exemplos/corridas/saudavel exemplos/corridas/mais-suave` → `OK: uma mudança só (confirme com outra semente)`
- `python3 diario.py comparar exemplos/corridas/saudavel exemplos/corridas/tres-mudancas` → `NÃO: 3 mudanças juntas; qual delas fez efeito?`

### Passo 7. Um gesto, com licença

🧠 Você lê o termo · ⚙️ script faz a triagem. `movimento.py` já veio no passo 3. Copie `cp $K/licenca.py .` ou use o pedido:

> Escreva licenca.py. Ele lê uma ficha .json com nome, base, uso (estudo, pesquisa ou produto), quem (pessoa, academico ou empresa) e republica_dado. Abra a licença oficial de cada base que eu usar, copie as condições, o link e a data de leitura. Base desconhecida não passa: peça licença, link, data e a declaração "permite". Diga no começo do arquivo que é triagem, e não parecer jurídico.

Conferência:

- `python3 movimento.py gerar ~/fth5/aceno.csv` → `OK: aceno gravado, 181 quadros a 30 por segundo`
- `python3 movimento.py conferir ~/fth5/aceno.csv --fps 30` → `OK: movimento pronto para o csv_to_npz.py`
- `python3 licenca.py conferir exemplos/dados/lafan1-produto.json` → `NÃO: LAFAN1 não permite uso comercial (CC BY-NC-ND 4.0)`

### Passo 8. O chão difícil e a queda

🤖 IA escreve · ⚙️ script confere. `terreno.py` repete a regra do treinador: sobe de nível quem termina a mais de 4 metros do começo; desce quem anda menos da metade do que a velocidade pedida daria em 20 segundos. Copie com `cp $K/terreno.py .`

`queda.py`, inteiro:

```python
#!/usr/bin/env python3
"""queda.py — em que quadro o treino desiste do robô que cai?

  python3 queda.py exemplos/queda.csv                 limite de 70 graus, o da tarefa de andar
  python3 queda.py exemplos/queda.csv --limite 180    como se a tarefa deixasse o robô no chão

O arquivo é o mesmo do movimento.py (36 números por quadro). A inclinação é o ângulo entre o "para cima" do robô e o
do mundo, como em bad_orientation (mjlab 1.6.0, envs/mdp/terminations.py). O limite de 70 graus está no fell_over de
src/tasks/velocity/velocity_env_cfg.py (unitree_rl_mjlab 9a8e131).
"""
import argparse
import math
import sys
from pathlib import Path

from movimento import COLUNAS, ler


def inclinacao(q):
    """graus entre o eixo vertical do corpo e o do mundo, a partir do quatérnio x, y, z, w"""
    x, y = q[3], q[4]
    return math.degrees(math.acos(max(-1.0, min(1.0, 1 - 2 * (x * x + y * y)))))


def main():
    p = argparse.ArgumentParser(description="em que quadro o treino desiste do robô que cai")
    p.add_argument("arquivo")
    p.add_argument("--limite", type=float, default=70.0, help="graus")
    p.add_argument("--fps", type=float, default=30)
    a = p.parse_args()
    arq = Path(a.arquivo).expanduser()
    if not arq.exists():
        sys.exit(f"NÃO: não achei {a.arquivo}")
    if a.fps <= 0:
        sys.exit("NÃO: o fps tem de ser maior que zero")
    qs = ler(arq)
    if not qs or any(len(q) != COLUNAS for q in qs):
        sys.exit(f"NÃO: o arquivo pede {COLUNAS} números por linha")
    graus = [inclinacao(q) for q in qs]
    total = (len(qs) - 1) / a.fps
    print(f"{len(qs)} quadros · inclinação de {graus[0]:.0f} a {max(graus):.0f} graus")
    passou = next((i for i, g in enumerate(graus) if g > a.limite), None)
    if passou is None:
        print(f"EPISÓDIO SEGUE: nunca passou de {a.limite:.0f} graus")
        print(f"o robô vive os {f'{total:.1f}'.replace('.', ',')} s, até no chão")
        return 0
    t = passou / a.fps
    print(f"EPISÓDIO ACABA no quadro {passou + 1} ({f'{t:.2f}'.replace('.', ',')} s), ao passar de {a.limite:.0f} graus")
    print(f"os {f'{total - t:.2f}'.replace('.', ',')} s seguintes, no chão, ele nunca treina")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Conferência:

- `python3 terreno.py regra --velocidade 0.3 --andou 3.5` → `FICA no nível`
- `python3 queda.py exemplos/queda.csv` → `EPISÓDIO ACABA no quadro 35 (1,13 s), ao passar de 70 graus`

Esse segundo comando mostra por que o robô que anda não levanta: o treino acaba antes de ele chegar ao chão. O kit não ensina a levantar.

### Passo 9. A ficha e os testes

🧠 Você preenche · ⚙️ script cobra. Copie `cp $K/ficha.py .` ou use o pedido:

> Escreva ficha.py com dois comandos. "modelo" grava uma ficha .json vazia e nunca escreve por cima. "conferir" cobra: política exportada na pasta, 20 episódios ou mais, 3 sementes, empurrão, segundo simulador com 5 episódios ou mais, quedas contadas nos dois, 2 limites escritos e prova para quem diz que usou robô real. Liste cada falta. Diga na saída que o programa leu a ficha e não refez os episódios.

Agora os testes e os roteiros da placa:

```sh
cp $K/testes/testar.py testes/ && cp $K/gpu/*.sh $K/gpu/avaliar.py gpu/
```

Conferência:

- `python3 ficha.py conferir exemplos/fichas/sem-prova.json` → `NÃO: 7 ponto(s) sem prova`
- `python3 ficha.py conferir exemplos/fichas/completa.json` → `OK: ficha completa · robô real: não testado`
- `python3 testes/testar.py` → `Ran 13 tests` e `OK`

Se um teste falhar, a saída mostra o comando e o que veio no lugar.

O kit está pronto. Daqui em diante é a máquina com placa.

### Passo 10. O treino, na máquina com placa NVIDIA

**Conferido no código em 28/12/2026 e ainda não rodado pelo INEMA.** Por isso este passo não mostra saída, tempo nem resultado. Os roteiros procuram o kit em `~/formacao-fth-treinar-kit`: nessa máquina, clone o kit pronto nesse lugar.

🧠 Você liga o interruptor · ⚙️ script roda. Sem `TREINO_GPU=1`, nada é instalado e nada treina:

```sh
bash gpu/capturar.sh
```

Conferência: `bash gpu/capturar.sh` → `TREINO_GPU desligado: nada foi instalado e nada treinou. Faltam as saídas de:`

Na máquina certa, uma etapa por vez, sempre dentro de `~/formacao-fth-treinar-kit`:

| Ordem | Comando | Pronto quando |
|---|---|---|
| 1 | `TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar` | a lista de tarefas do G1 aparece |
| 2 | `TREINO_GPU=1 bash gpu/capturar.sh a2b-fumaca` | existe o `model_4.pt` |
| 3 | `TREINO_GPU=1 bash gpu/capturar.sh a2c-treinar` | `OK: corrida completa` |
| 4 | `TREINO_GPU=1 bash gpu/capturar.sh a3a-curvas` | você viu o robô e fechou a janela |
| 5 | `TREINO_GPU=1 bash gpu/capturar.sh a4a-uma-mudanca` | o diário lista uma mudança só |
| 6 | `TREINO_GPU=1 bash gpu/capturar.sh a8a-avaliar` | sai o trecho `prova_sim` para colar na ficha |

`a5a-imitar` (gesto) e `a6a-terreno` (chão irregular) são treinos à parte. O segundo simulador se roda à mão, com os comandos da aula 8 do curso. Os números que saírem são da sua máquina: anote a data e a versão junto.

## 5. Agendamento e monitoramento

Não há agendamento. Os programas rodam quando você chama e não usam a internet. Na máquina com placa, a saída de cada roteiro fica em `gpu/saidas/<etapa>.txt`, e as corridas ficam em `~/unitree_rl_mjlab/logs/rsl_rl/`. Para parar um treino, use Ctrl+C: os checkpoints já salvos continuam na pasta.

## 6. Quando der errado

| O que aparece | O que fazer |
|---|---|
| `NÃO: não achei a pasta da corrida` | Confira o caminho. O exemplo só existe depois do passo 3 |
| `NÃO: falta policy.onnx` | O treino parou no meio. Use outra corrida ou treine de novo |
| `SEM DADOS` nas curvas | Há menos de 10 pontos gravados. Deixe treinar mais |
| `NÃO: 3 mudanças juntas` | Separe em treinos diferentes, uma mudança em cada |
| `erro: junta acima de 6,3: parece grau` | Converta os ângulos para radianos |
| `… salta a … rad/s: fps errado?` | Informe os quadros por segundo certos em `--fps` |
| `NÃO: … já existe; não escrevo por cima` | Escolha outro nome para a ficha |
| `ModuleNotFoundError: No module named 'comum'` | Falta copiar `comum.py` para a mesma pasta |
| `NÃO: falta o conda` | Instale o Miniconda, abra outro terminal e repita |

## 7. Próximos passos

- **Outro robô:** troque a lista `JUNTAS` e a postura `PARADO` em `movimento.py`, os 24 passos e os 0,02 segundo em `comum.py`, e rode os testes.
- **Outro treinador:** confira os nomes das curvas em `curvas.py` com `python3 curvas.py <corrida> --lista`.
- **Outra base de movimento:** leia a licença, acrescente em `BASES`, no `licenca.py`, com o link e a data.
- **Robô real:** é outra etapa, com pórtico e parada de emergência. Veja [Da simulação ao chão](https://inematds.github.io/formacao-fth-sim2real-v72/) e [Operar](https://inematds.github.io/formacao-fth-operar-v72/).
- **Mudou o kit?** Refaça os exemplos, rode os testes e atualize README, playbook e guia no mesmo commit.
