# Training with Proof

[![Training with Proof](guia/assets/banner-en.jpg)](https://inematds.github.io/formacao-fth-treinar-kit/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

You want to train a humanoid in the simulator and be able to tell whether it really learned. This free kit has ten small Python programs that support the training of the Unitree G1. Before training, they check whether your machine can train and work out how big the training is. During training, they read what the run recorded. Afterward, they require a fact sheet with the falls counted and the robot's limits. It's for people who can code a little in Python. The rehearsal runs on any computer, with no graphics card and no robot.

The training itself runs on [unitree_rl_mjlab](https://github.com/unitreerobotics/unitree_rl_mjlab), Unitree's open source program, which we call the trainer here. It needs an NVIDIA card. **INEMA has not run this training yet.** The commands were checked against the code on December 28, 2026, and the sample runs are made up for rehearsal.

## 📖 User guide

- [Illustrated guide, in 5 parts](https://inematds.github.io/formacao-fth-treinar-kit/guia/en/)
- 🎬 Video: [The robot walks perfectly, until the push](https://www.youtube.com/watch?v=rKmSVmPnm1k) (2 min 44 s, in Portuguese)
- 🎬 Video: [19 falls in 30 in the simulator](https://www.youtube.com/watch?v=3dSJy6VMn88) (Short, 43 s, in Portuguese)
- [FTH 5 course · Train a real humanoid](https://inematds.github.io/formacao-fth-treinar-v73/): 8 free lessons that use this kit
- [Playbook: from an empty folder to the kit](PLAYBOOK.md) (in Portuguese)

## Ask your AI

Paste this into Claude Code or Codex:

```text
Read the repository https://github.com/inematds/formacao-fth-treinar-kit (README and the Python programs).
Explain in plain language what the kit does. Don't change anything yet.
After I say yes:
1. Download the kit to my home folder and run the tests.
2. Check whether my machine can train or only follow along, and tell me what's missing.
3. Work out the numbers for the standard training run and explain each line.
4. Read the sample training runs "saudavel", "colapso" and "atalho", one at a time. Before showing the verdict, ask for my guess.
5. Create a blank fact sheet and explain what I would have to test to fill it in.
Remember that the sample training runs are made up. Don't install the training program, don't turn on the graphics card, and don't use any paid service unless I ask.
```

## How much it costs

The kit, the guide, and the course are free, and nothing here charges per use. If you ask an AI for help, that usage counts toward your plan's limit. To train for real, you need a Linux computer with an NVIDIA card, your own or rented: check the price on the service's website. You don't need the robot.

## What's in the kit

This kit helps you train a humanoid in the simulator and tell whether it really learned. For that, you get:

**Ten small programs**

- **Machine** ([maquina.py](maquina.py)): tells you whether your computer can train or only follow along.
- **Plan** ([plano.py](plano.py)): does the training math before you turn on the card.
- **Run** ([corrida.py](corrida.py)): checks that the folder saved by the training is complete.
- **Curves** ([curvas.py](curvas.py)): reads the training and points out a plateau, collapse, or shortcut.
- **Log** ([diario.py](diario.py)): compares two trainings and records only one change at a time.
- **Motion** ([movimento.py](movimento.py)): creates a wave and checks a gesture file.
- **License** ([licenca.py](licenca.py)): screens the use of a motion. It is not legal advice.
- **Terrain** ([terreno.py](terreno.py)): shows when the robot moves on to harder ground.
- **Fall** ([queda.py](queda.py)): finds the moment the training gives up on a fallen robot. It explains why the robot doesn't get up; it doesn't teach it to get up.
- **Fact sheet** ([ficha.py](ficha.py)): requires the fall count and the limits. It reads what you declared; it doesn't redo the proof.

**And what comes with them**

- **Scripts for the machine with a graphics card** ([gpu/](gpu)): install, test, train, tune, imitate, terrain, and count falls. Checked against the code, not yet run by us.
- **Fall counter** ([gpu/avaliar.py](gpu/avaliar.py)): 30 episodes with pushes, across 3 seeds, how many robots actually got pushed, and a snippet ready to paste into the fact sheet.
- **Five rehearsal runs** ([exemplos/corridas/](exemplos/corridas)): made up, with a warning on screen.
- **Sample fact sheets** ([exemplos/](exemplos)): for machine, license, and proof, both good and bad.
- **16 automated tests** ([testes/testar.py](testes/testar.py)): check the kit's answers in seconds.
- **One tag per lesson**: `aula1` to `aula8`.
- **[Playbook](PLAYBOOK.md)** (in Portuguese): teaches you to build the kit from an empty folder, with requests for the AI.

---

## Technical installation

Python 3.10 or newer and Git. Standard library only. Checked on Linux with Python 3.12 on December 28, 2026.

Clone into your home folder: the scripts in `gpu/` look for the kit in `~/formacao-fth-treinar-kit`.

```sh
git clone https://github.com/inematds/formacao-fth-treinar-kit.git ~/formacao-fth-treinar-kit
cd ~/formacao-fth-treinar-kit
python3 testes/testar.py
```

The output ends with `Ran 16 tests` and `OK`.

### Commands

| Command | What it's for |
|---|---|
| `python3 maquina.py` | Looks at this machine and says `TRILHA: TREINAR` (track: train) or `TRILHA: ACOMPANHAR` (track: follow along) |
| `python3 plano.py --robos 64 --iteracoes 5` | Steps, simulated lifetime, and checkpoints (the saved copies); with no options, calculates the default training |
| `python3 corrida.py exemplos/corridas/saudavel` | Checks the run's files |
| `python3 curvas.py exemplos/corridas/atalho` | Five curves and one verdict; `--lista` shows the recorded curves |
| `python3 diario.py comparar exemplos/corridas/saudavel exemplos/corridas/mais-suave` | What changed between two runs; `anotar` writes to `~/fth5/diario.md` |
| `python3 movimento.py gerar ~/fth5/aceno.csv` | Creates the wave; `conferir` looks for format errors |
| `python3 licenca.py bases` | Licenses already read; `conferir ficha.json` judges a use |
| `python3 terreno.py regra --velocidade 0.3 --andou 3.5` | Moves up a level, stays, or moves down; there are also `tabela` (table) and `turma` (group) |
| `python3 queda.py exemplos/queda.csv` | At which frame the episode ends |
| `python3 ficha.py conferir exemplos/fichas/completa.json` | Requires the proof; `modelo ficha.json` creates an empty one |

Exit codes of the programs that judge: `0` passed, `1` did not pass or there was an input error. An unknown option exits with `2`.

### One tag per lesson

| Tag | What's added | [Course](https://inematds.github.io/formacao-fth-treinar-v73/) lesson |
|---|---|---|
| `aula1` | `maquina.py` | Can your computer train a humanoid, or only follow along? |
| `aula2` | `plano.py`, `corrida.py`, `comum.py` | The first training: five iterations before ten thousand |
| `aula3` | `curvas.py` | The reward went up. Is the robot walking better? |
| `aula4` | `diario.py` | Change just one thing and know what worked |
| `aula5` | `movimento.py`, `licenca.py` | Teaching a gesture: the motion, the license, and the training |
| `aula6` | `terreno.py` | Steps and rough ground: who decides when to make it harder |
| `aula7` | `queda.py` | Why a robot that walks doesn't know how to get up |
| `aula8` | `ficha.py`, tests | Prove it before you trust it: second simulator and fact sheet |

`git checkout aula3` leaves the folder the way lesson 3 needs it. `git checkout main` goes back to the full version.

### Machine with an NVIDIA card

Linux x86_64, driver 550 or newer, and `conda` installed. Nothing trains without the switch:

```sh
bash gpu/capturar.sh                                       # only lists what's missing
TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca  # installs and runs the short test
```

| Script | What it does |
|---|---|
| `a2a-instalar` | Downloads the trainer at version 9a8e131 and creates the environment |
| `a2b-fumaca` | Short test: 64 robots, 5 iterations |
| `a2c-treinar` | Default G1 training on flat ground, 4,096 robots |
| `a3a-curvas` | Reads the curves and opens the robot in the simulator |
| `a4a-uma-mudanca` | Changes one weight, trains, and compares |
| `a5a-imitar` | Converts the wave and trains the imitation |
| `a6a-terreno` | Trains on rough ground |
| `a8a-avaliar` | Counts falls over 30 episodes with pushes |

Checked against the trainer's code on December 28, 2026, and **not yet run by INEMA**. In the fall counter, only the counting function has a test. That's why we don't publish any training time or result.

### Limitations

- The runs in `exemplos/` are made up. Each one includes a `FABRICADO.txt`, and the kit warns you on screen.
- The verdict from `curvas.py` is a screening based on a simple rule. You are the one who confirms it, by watching the robot in the simulator.
- `ficha.py` checks that the proof was declared and is consistent. It doesn't redo the episodes.
- The calculations and files follow the 29-joint Unitree G1.
- The kit does not control any robot. Moving to the real robot is covered in the courses [From simulation to the ground](https://inematds.github.io/formacao-fth-sim2real-v72/) and [Operate](https://inematds.github.io/formacao-fth-operar-v72/).

## The process, from start to finish

🧠 person · ⚙️ script · 🤖 AI

| # | Step | Command | Who does it |
|---|---|---|---|
| 1 | See whether the machine can train | `python3 maquina.py` | ⚙️ |
| 2 | Do the training math | `python3 plano.py` | ⚙️ |
| 3 | Install the trainer and run the short test (NVIDIA card) | `TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca` | 🧠 decides · ⚙️ runs |
| 4 | Launch the default training (NVIDIA card) | `TREINO_GPU=1 bash gpu/capturar.sh a2c-treinar` | 🧠 decides · ⚙️ runs |
| 5 | Check the folder and read the curves | `python3 corrida.py <corrida>` and `python3 curvas.py <corrida>` | ⚙️ |
| 6 | Watch the robot in the simulator and write the hypothesis | `TREINO_GPU=1 bash gpu/capturar.sh a3a-curvas` | 🧠 |
| 7 | Change one thing, train, compare, and log it | `python3 diario.py anotar <base> <nova> --hipotese "…" --decisao manter` | 🧠 decides · ⚙️ compares |
| 8 | If teaching a gesture, check the license and the file | `python3 licenca.py conferir <ficha.json>` and `python3 movimento.py conferir <arquivo.csv>` | ⚙️ · 🧠 reads the terms |
| 9 | Count the falls with pushes (NVIDIA card) | `TREINO_GPU=1 bash gpu/capturar.sh a8a-avaliar` | ⚙️ |
| 10 | Test in the second simulator (lesson 8 of the course) | manual | 🧠 |
| 11 | Fill in and check the fact sheet | `python3 ficha.py conferir ~/fth5/ficha.json` | 🧠 fills in · ⚙️ verifies |

The 🤖 AI can run the ⚙️ steps and explain the answers, using the prompt near the top of this page.

**To maintain the kit:** 🧠 changes the code → ⚙️ `python3 exemplos/fabricar.py` regenerates the examples → ⚙️ `python3 testes/testar.py` checks → 🧠 updates this README, the playbook, and the guide in the same commit.

## See also

- [Train Your Humanoid](https://inematds.github.io/treine-seu-humanoide/guia/en/): what each model brings out of the box and what your version lets you teach.
- [Walking](https://inematds.github.io/formacao-fth-locomocao-v72/) (FTH 1): what policy and reward are.

## License

MIT. The trademarks mentioned belong to their manufacturers. This is an independent project, not affiliated with them.
