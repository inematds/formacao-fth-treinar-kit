# Treino com Prova

[![Treino com Prova](guia/assets/banner.jpg)](https://inematds.github.io/formacao-fth-treinar-kit/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você quer treinar um humanoide no simulador e saber dizer se ele aprendeu mesmo. Este kit gratuito traz dez programas pequenos em Python que acompanham o treino do Unitree G1: antes, dizem se a sua máquina treina e fazem a conta; durante, leem o que o treino gravou; depois, cobram uma ficha com as quedas contadas e os limites do robô. Serve para quem programa um pouco em Python. O ensaio roda em qualquer computador, sem placa de vídeo e sem robô.

O treino em si roda no [unitree_rl_mjlab](https://github.com/unitreerobotics/unitree_rl_mjlab), o programa aberto da Unitree, que aqui chamamos de treinador. Ele pede placa NVIDIA. **O INEMA ainda não rodou esses treinos.** Os comandos foram conferidos no código em 28/12/2026, e as corridas de exemplo são fabricadas para ensaio.

## 📖 Guia de uso

- [Guia ilustrado, em 5 partes](https://inematds.github.io/formacao-fth-treinar-kit/guia/)
- 🎬 Vídeo: [O robô anda perfeito, até o empurrão](https://www.youtube.com/watch?v=rKmSVmPnm1k) (2 min 44 s)
- 🎬 Vídeo: [19 quedas em 30 no simulador](https://www.youtube.com/watch?v=3dSJy6VMn88) (Short, 43 s)
- [Curso FTH 5 · Treinar um humanoide de verdade](https://inematds.github.io/formacao-fth-treinar-v73/): 8 aulas grátis que usam este kit
- [Playbook: da pasta vazia ao kit](PLAYBOOK.md)

## Peça para a sua IA

Cole no Claude Code ou no Codex:

```text
Leia o repositório https://github.com/inematds/formacao-fth-treinar-kit (README e os programas em Python).
Explique em linguagem simples o que o kit faz. Não mude nada ainda.
Depois do meu sim:
1. Baixe o kit na minha pasta pessoal e rode os testes.
2. Confira se a minha máquina treina ou só acompanha, e diga o que falta.
3. Faça a conta do treino padrão e explique cada linha.
4. Leia os treinos de exemplo "saudavel", "colapso" e "atalho", um por vez. Antes de mostrar o veredito, pergunte o meu palpite.
5. Crie uma ficha vazia e explique o que eu teria de testar para preencher.
Lembre que os treinos de exemplo são fabricados. Não instale o programa de treino, não ligue a placa de vídeo e não use serviço pago sem eu pedir.
```

## Quanto custa

O kit, o guia e o curso são grátis, e nada aqui cobra por uso. Se você pedir ajuda a uma IA, ela gasta o limite do seu plano. Para treinar de verdade, você precisa de um computador com Linux e placa NVIDIA, seu ou alugado: confira o preço no site do serviço. O robô não é necessário.

## O que vem no kit

Este kit serve para você treinar um humanoide no simulador e saber dizer se ele aprendeu mesmo. Para isso, você recebe:

**Dez programas pequenos**

- **Máquina** ([maquina.py](maquina.py)): diz se o seu computador treina ou só acompanha.
- **Plano** ([plano.py](plano.py)): faz a conta do treino antes de ligar a placa.
- **Corrida** ([corrida.py](corrida.py)): confere se a pasta que o treino gravou está completa.
- **Curvas** ([curvas.py](curvas.py)): lê o treino e aponta platô, colapso ou atalho.
- **Diário** ([diario.py](diario.py)): compara dois treinos e só anota uma mudança por vez.
- **Movimento** ([movimento.py](movimento.py)): cria um aceno e confere o arquivo de um gesto.
- **Licença** ([licenca.py](licenca.py)): faz a triagem do uso de um movimento. Não é parecer jurídico.
- **Terreno** ([terreno.py](terreno.py)): mostra quando o robô vai para um chão mais difícil.
- **Queda** ([queda.py](queda.py)): acha o instante em que o treino desiste de quem caiu. Explica por que o robô não levanta; não ensina a levantar.
- **Ficha** ([ficha.py](ficha.py)): cobra as quedas contadas e os limites. Lê o que você declarou; não refaz a prova.

**E o que vem junto**

- **Roteiros para a máquina com placa** ([gpu/](gpu)): instalar, testar, treinar, ajustar, imitar, terreno e contar quedas. Conferidos no código, ainda não rodados por nós.
- **Contador de quedas** ([gpu/avaliar.py](gpu/avaliar.py)): 30 episódios com empurrão, em 3 sementes, quantos robôs levaram mesmo o empurrão, e o trecho pronto para colar na ficha.
- **Cinco corridas de ensaio** ([exemplos/corridas/](exemplos/corridas)): fabricadas, com o aviso na tela.
- **Fichas de exemplo** ([exemplos/](exemplos)): de máquina, de licença e de prova, boas e ruins.
- **16 testes automáticos** ([testes/testar.py](testes/testar.py)): conferem as respostas do kit em segundos.
- **Uma tag por aula**: `aula1` a `aula8`.
- **[Playbook](PLAYBOOK.md)**: ensina a montar o kit da pasta vazia, com pedidos para a IA.

---

## Instalação técnica

Python 3.10 ou mais novo e Git. Só biblioteca padrão. Conferido em Linux com Python 3.12 em 28/12/2026.

Clone na sua pasta pessoal: os roteiros de `gpu/` procuram o kit em `~/formacao-fth-treinar-kit`.

```sh
git clone https://github.com/inematds/formacao-fth-treinar-kit.git ~/formacao-fth-treinar-kit
cd ~/formacao-fth-treinar-kit
python3 testes/testar.py
```

A saída termina em `Ran 16 tests` e `OK`.

### Comandos

| Comando | Para que serve |
|---|---|
| `python3 maquina.py` | Olha esta máquina e diz `TRILHA: TREINAR` ou `TRILHA: ACOMPANHAR` |
| `python3 plano.py --robos 64 --iteracoes 5` | Passos, vida simulada e checkpoints (as cópias salvas); sem opções, calcula o treino padrão |
| `python3 corrida.py exemplos/corridas/saudavel` | Confere os arquivos da corrida |
| `python3 curvas.py exemplos/corridas/atalho` | Cinco curvas e um veredito; `--lista` mostra as curvas gravadas |
| `python3 diario.py comparar exemplos/corridas/saudavel exemplos/corridas/mais-suave` | O que mudou entre duas corridas; `anotar` grava em `~/fth5/diario.md` |
| `python3 movimento.py gerar ~/fth5/aceno.csv` | Cria o aceno; `conferir` procura erro de formato |
| `python3 licenca.py bases` | Licenças já lidas; `conferir ficha.json` julga um uso |
| `python3 terreno.py regra --velocidade 0.3 --andou 3.5` | Sobe, fica ou desce de nível; há também `tabela` e `turma` |
| `python3 queda.py exemplos/queda.csv` | Em que quadro o episódio acaba |
| `python3 ficha.py conferir exemplos/fichas/completa.json` | Cobra a prova; `modelo ficha.json` cria uma vazia |

Saídas dos programas que julgam: `0` passou, `1` não passou ou houve erro de entrada. Opção desconhecida sai com `2`.

### Uma tag por aula

| Tag | O que entra | Aula do [curso](https://inematds.github.io/formacao-fth-treinar-v73/) |
|---|---|---|
| `aula1` | `maquina.py` | Seu computador treina um humanoide ou só acompanha? |
| `aula2` | `plano.py`, `corrida.py`, `comum.py` | O primeiro treino: cinco iterações antes de dez mil |
| `aula3` | `curvas.py` | A recompensa subiu. O robô está andando melhor? |
| `aula4` | `diario.py` | Mude uma coisa só e saiba o que funcionou |
| `aula5` | `movimento.py`, `licenca.py` | Ensinar um gesto: o movimento, a licença e o treino |
| `aula6` | `terreno.py` | Degrau e chão irregular: quem decide a hora de dificultar |
| `aula7` | `queda.py` | Por que o robô que anda não sabe levantar |
| `aula8` | `ficha.py`, testes | Prove antes de confiar: segundo simulador e ficha |

`git checkout aula3` deixa a pasta como a aula 3 precisa. `git checkout main` volta para a versão inteira.

### Máquina com placa NVIDIA

Linux x86_64, driver 550 ou mais novo e `conda` instalado. Nada treina sem o interruptor:

```sh
bash gpu/capturar.sh                                       # só lista o que falta
TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca  # instala e roda o teste curto
```

| Roteiro | O que faz |
|---|---|
| `a2a-instalar` | Baixa o treinador na versão 9a8e131 e cria o ambiente |
| `a2b-fumaca` | Teste curto: 64 robôs, 5 iterações |
| `a2c-treinar` | Treino padrão do G1 no plano, 4.096 robôs |
| `a3a-curvas` | Lê as curvas e abre o robô no simulador |
| `a4a-uma-mudanca` | Muda um peso, treina e compara |
| `a5a-imitar` | Converte o aceno e treina a imitação |
| `a6a-terreno` | Treina em chão irregular |
| `a8a-avaliar` | Conta quedas em 30 episódios com empurrão |

Conferidos no código do treinador em 28/12/2026 e **ainda não rodados pelo INEMA**. No contador de quedas, só a função que conta tem teste. Por isso não publicamos tempo nem resultado de treino.

### Limites

- As corridas em `exemplos/` são inventadas. Cada uma leva um `FABRICADO.txt`, e o kit avisa na tela.
- O veredito de `curvas.py` é triagem por regra simples. Quem confirma é você, vendo o robô no simulador.
- `ficha.py` confere se a prova foi declarada e é coerente. Não refaz os episódios.
- As contas e os arquivos seguem o Unitree G1 de 29 juntas.
- O kit não comanda robô. A passagem para o robô real está nos cursos [Da simulação ao chão](https://inematds.github.io/formacao-fth-sim2real-v72/) e [Operar](https://inematds.github.io/formacao-fth-operar-v72/).

## O processo, do início ao fim

🧠 pessoa · ⚙️ script · 🤖 IA

| # | Passo | Comando | Quem faz |
|---|---|---|---|
| 1 | Ver se a máquina treina | `python3 maquina.py` | ⚙️ |
| 2 | Fazer a conta do treino | `python3 plano.py` | ⚙️ |
| 3 | Instalar o treinador e rodar o teste curto (placa NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca` | 🧠 decide · ⚙️ roda |
| 4 | Soltar o treino padrão (placa NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a2c-treinar` | 🧠 decide · ⚙️ roda |
| 5 | Conferir a pasta e ler as curvas | `python3 corrida.py <corrida>` e `python3 curvas.py <corrida>` | ⚙️ |
| 6 | Ver o robô no simulador e escrever a hipótese | `TREINO_GPU=1 bash gpu/capturar.sh a3a-curvas` | 🧠 |
| 7 | Mudar uma coisa, treinar, comparar e anotar | `python3 diario.py anotar <base> <nova> --hipotese "…" --decisao manter` | 🧠 decide · ⚙️ compara |
| 8 | Se for ensinar um gesto, conferir licença e arquivo | `python3 licenca.py conferir <ficha.json>` e `python3 movimento.py conferir <arquivo.csv>` | ⚙️ · 🧠 lê o termo |
| 9 | Contar as quedas com empurrão (placa NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a8a-avaliar` | ⚙️ |
| 10 | Testar no segundo simulador (aula 8 do curso) | manual | 🧠 |
| 11 | Preencher e conferir a ficha | `python3 ficha.py conferir ~/fth5/ficha.json` | 🧠 preenche · ⚙️ cobra |

A 🤖 IA pode rodar os passos ⚙️ e explicar as respostas, com o pedido do começo desta página.

**Para manter o kit:** 🧠 muda o código → ⚙️ `python3 exemplos/fabricar.py` refaz os exemplos → ⚙️ `python3 testes/testar.py` confere → 🧠 atualiza este README, o playbook e o guia no mesmo commit.

## Veja também

- [Treine seu Humanoide](https://inematds.github.io/treine-seu-humanoide/guia/): o que cada modelo traz da caixa e o que a sua versão deixa ensinar.
- [Andar](https://inematds.github.io/formacao-fth-locomocao-v72/) (FTH 1): o que são política e recompensa.

## Licença

MIT. As marcas citadas pertencem aos fabricantes. Projeto independente, sem ligação com eles.
