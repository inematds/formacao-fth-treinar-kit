# Entrenamiento con Prueba

[![Entrenamiento con Prueba](guia/assets/banner-es.jpg)](https://inematds.github.io/formacao-fth-treinar-kit/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Quieres entrenar un humanoide en el simulador y saber decir si de verdad aprendió. Este kit gratuito trae diez programas pequeños en Python que acompañan el entrenamiento del Unitree G1: antes, dicen si tu máquina puede entrenar y hacen las cuentas; durante, leen lo que grabó el entrenamiento; después, exigen una ficha con las caídas contadas y los límites del robot. Es para quien programa un poco en Python. El ensayo corre en cualquier computadora, sin tarjeta gráfica y sin robot.

El entrenamiento en sí corre en [unitree_rl_mjlab](https://github.com/unitreerobotics/unitree_rl_mjlab), el programa abierto de Unitree, que aquí llamamos entrenador. Necesita una tarjeta NVIDIA. **INEMA todavía no ha corrido estos entrenamientos.** Los comandos se revisaron contra el código el 28/12/2026, y las corridas de ejemplo son fabricadas para ensayar.

## 📖 Guía de uso

- [Guía ilustrada, en 5 partes](https://inematds.github.io/formacao-fth-treinar-kit/guia/es/)
- 🎬 Vídeo: [El robot camina perfecto, hasta el empujón](https://www.youtube.com/watch?v=rKmSVmPnm1k) (2 min 44 s, en portugués)
- 🎬 Vídeo: [19 caídas en 30 en el simulador](https://www.youtube.com/watch?v=3dSJy6VMn88) (Short, 43 s, en portugués)
- [Curso FTH 5 · Entrenar un humanoide de verdad](https://inematds.github.io/formacao-fth-treinar-v73/): 8 clases gratis que usan este kit
- [Playbook: de la carpeta vacía al kit](PLAYBOOK.md) (en portugués)

## Pídeselo a tu IA

Pega esto en Claude Code o en Codex:

```text
Lee el repositorio https://github.com/inematds/formacao-fth-treinar-kit (README y los programas en Python).
Explica en lenguaje sencillo qué hace el kit. No cambies nada todavía.
Después de que yo diga que sí:
1. Descarga el kit en mi carpeta personal y ejecuta las pruebas.
2. Revisa si mi máquina entrena o solo acompaña, y di qué falta.
3. Haz la cuenta del entrenamiento estándar y explica cada línea.
4. Lee los entrenamientos de ejemplo "saudavel", "colapso" y "atalho", uno a la vez. Antes de mostrar el veredicto, pregúntame qué creo.
5. Crea una ficha vacía y explica qué tendría que probar para completarla.
Recuerda que los entrenamientos de ejemplo son inventados. No instales el programa de entrenamiento, no enciendas la tarjeta gráfica y no uses servicios de pago sin que yo lo pida.
```

## Cuánto cuesta

El kit, la guía y el curso son gratis, y nada aquí cobra por uso. Si le pides ayuda a una IA, consume el límite de tu plan. Para entrenar de verdad, necesitas una computadora con Linux y tarjeta NVIDIA, propia o alquilada: revisa el precio en el sitio del servicio. No necesitas el robot.

## Qué incluye el kit

Este kit te sirve para entrenar un humanoide en el simulador y saber decir si de verdad aprendió. Para eso, recibes:

**Diez programas pequeños**

- **Máquina** ([maquina.py](maquina.py)): dice si tu computadora puede entrenar o solo acompañar.
- **Plan** ([plano.py](plano.py)): hace las cuentas del entrenamiento antes de encender la tarjeta.
- **Corrida** ([corrida.py](corrida.py)): revisa si la carpeta que grabó el entrenamiento está completa.
- **Curvas** ([curvas.py](curvas.py)): lee el entrenamiento y señala estancamiento, colapso o atajo.
- **Registro** ([diario.py](diario.py)): compara dos entrenamientos y solo anota un cambio a la vez.
- **Movimiento** ([movimento.py](movimento.py)): crea un saludo con la mano y revisa el archivo de un gesto.
- **Licencia** ([licenca.py](licenca.py)): hace una primera revisión del uso de un movimiento. No es una opinión legal.
- **Terreno** ([terreno.py](terreno.py)): muestra cuándo el robot pasa a un suelo más difícil.
- **Caída** ([queda.py](queda.py)): encuentra el instante en que el entrenamiento abandona a quien se cayó. Explica por qué el robot no se levanta; no le enseña a levantarse.
- **Ficha** ([ficha.py](ficha.py)): exige las caídas contadas y los límites. Lee lo que declaraste; no rehace la prueba.

**Y lo que viene además**

- **Scripts para la máquina con tarjeta** ([gpu/](gpu)): instalar, probar, entrenar, ajustar, imitar, terreno y contar caídas. Revisados contra el código, todavía no los hemos corrido.
- **Contador de caídas** ([gpu/avaliar.py](gpu/avaliar.py)): 30 episodios con empujones, en 3 semillas, cuántos robots recibieron de verdad el empujón, y el fragmento listo para pegar en la ficha.
- **Cinco corridas de ensayo** ([exemplos/corridas/](exemplos/corridas)): fabricadas, con el aviso en pantalla.
- **Fichas de ejemplo** ([exemplos/](exemplos)): de máquina, de licencia y de prueba, buenas y malas.
- **16 pruebas automáticas** ([testes/testar.py](testes/testar.py)): revisan las respuestas del kit en segundos.
- **Un tag por clase**: `aula1` a `aula8`.
- **[Playbook](PLAYBOOK.md)** (en portugués): enseña a armar el kit desde la carpeta vacía, con pedidos para la IA.

---

## Instalación técnica

Python 3.10 o más nuevo y Git. Solo la biblioteca estándar. Verificado en Linux con Python 3.12 el 28/12/2026.

Clona en tu carpeta personal: los scripts de `gpu/` buscan el kit en `~/formacao-fth-treinar-kit`.

```sh
git clone https://github.com/inematds/formacao-fth-treinar-kit.git ~/formacao-fth-treinar-kit
cd ~/formacao-fth-treinar-kit
python3 testes/testar.py
```

La salida termina en `Ran 16 tests` y `OK`.

### Comandos

| Comando | Para qué sirve |
|---|---|
| `python3 maquina.py` | Revisa esta máquina y dice `TRILHA: TREINAR` (ruta: entrenar) o `TRILHA: ACOMPANHAR` (ruta: acompañar) |
| `python3 plano.py --robos 64 --iteracoes 5` | Pasos, vida simulada y checkpoints (las copias guardadas); sin opciones, calcula el entrenamiento estándar |
| `python3 corrida.py exemplos/corridas/saudavel` | Revisa los archivos de la corrida |
| `python3 curvas.py exemplos/corridas/atalho` | Cinco curvas y un veredicto; `--lista` muestra las curvas grabadas |
| `python3 diario.py comparar exemplos/corridas/saudavel exemplos/corridas/mais-suave` | Qué cambió entre dos corridas; `anotar` escribe en `~/fth5/diario.md` |
| `python3 movimento.py gerar ~/fth5/aceno.csv` | Crea el saludo con la mano; `conferir` busca errores de formato |
| `python3 licenca.py bases` | Licencias ya leídas; `conferir ficha.json` evalúa un uso |
| `python3 terreno.py regra --velocidade 0.3 --andou 3.5` | Sube, se queda o baja de nivel; también existen `tabela` y `turma` |
| `python3 queda.py exemplos/queda.csv` | En qué cuadro termina el episodio |
| `python3 ficha.py conferir exemplos/fichas/completa.json` | Exige la prueba; `modelo ficha.json` crea una vacía |

Códigos de salida de los programas que evalúan: `0` aprobó, `1` no aprobó o hubo un error de entrada. Una opción desconocida sale con `2`.

### Un tag por clase

| Tag | Qué incorpora | Clase del [curso](https://inematds.github.io/formacao-fth-treinar-v73/) |
|---|---|---|
| `aula1` | `maquina.py` | ¿Tu computadora entrena un humanoide o solo acompaña? |
| `aula2` | `plano.py`, `corrida.py`, `comum.py` | El primer entrenamiento: cinco iteraciones antes de diez mil |
| `aula3` | `curvas.py` | La recompensa subió. ¿El robot está caminando mejor? |
| `aula4` | `diario.py` | Cambia una sola cosa y entérate de qué funcionó |
| `aula5` | `movimento.py`, `licenca.py` | Enseñar un gesto: el movimiento, la licencia y el entrenamiento |
| `aula6` | `terreno.py` | Escalones y suelo irregular: quién decide cuándo subir la dificultad |
| `aula7` | `queda.py` | Por qué el robot que camina no sabe levantarse |
| `aula8` | `ficha.py`, pruebas | Comprueba antes de confiar: segundo simulador y ficha |

`git checkout aula3` deja la carpeta como la necesita la clase 3. `git checkout main` vuelve a la versión completa.

### Máquina con tarjeta NVIDIA

Linux x86_64, driver 550 o más nuevo y `conda` instalado. Nada entrena sin el interruptor:

```sh
bash gpu/capturar.sh                                       # solo lista lo que falta
TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca  # instala y corre la prueba corta
```

| Script | Qué hace |
|---|---|
| `a2a-instalar` | Descarga el entrenador en la versión 9a8e131 y crea el entorno |
| `a2b-fumaca` | Prueba corta: 64 robots, 5 iteraciones |
| `a2c-treinar` | Entrenamiento estándar del G1 en suelo plano, 4096 robots |
| `a3a-curvas` | Lee las curvas y abre el robot en el simulador |
| `a4a-uma-mudanca` | Cambia un peso, entrena y compara |
| `a5a-imitar` | Convierte el saludo con la mano y entrena la imitación |
| `a6a-terreno` | Entrena en suelo irregular |
| `a8a-avaliar` | Cuenta caídas en 30 episodios con empujones |

Revisados contra el código del entrenador el 28/12/2026 y **INEMA todavía no los ha corrido**. En el contador de caídas, solo la función que cuenta tiene prueba automática. Por eso no publicamos tiempos ni resultados de entrenamiento.

### Límites

- Las corridas en `exemplos/` son inventadas. Cada una lleva un `FABRICADO.txt`, y el kit avisa en pantalla.
- El veredicto de `curvas.py` es una primera revisión con reglas simples. Quien confirma eres tú, viendo el robot en el simulador.
- `ficha.py` revisa que la prueba se haya declarado y sea coherente. No rehace los episodios.
- Las cuentas y los archivos siguen el Unitree G1 de 29 articulaciones.
- El kit no controla ningún robot. El paso al robot real está en los cursos [De la simulación al suelo](https://inematds.github.io/formacao-fth-sim2real-v72/) y [Operar](https://inematds.github.io/formacao-fth-operar-v72/).

## El proceso, de principio a fin

🧠 persona · ⚙️ script · 🤖 IA

| # | Paso | Comando | Quién lo hace |
|---|---|---|---|
| 1 | Ver si la máquina puede entrenar | `python3 maquina.py` | ⚙️ |
| 2 | Hacer las cuentas del entrenamiento | `python3 plano.py` | ⚙️ |
| 3 | Instalar el entrenador y correr la prueba corta (tarjeta NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a2a-instalar a2b-fumaca` | 🧠 decide · ⚙️ ejecuta |
| 4 | Lanzar el entrenamiento estándar (tarjeta NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a2c-treinar` | 🧠 decide · ⚙️ ejecuta |
| 5 | Revisar la carpeta y leer las curvas | `python3 corrida.py <corrida>` y `python3 curvas.py <corrida>` | ⚙️ |
| 6 | Ver el robot en el simulador y escribir la hipótesis | `TREINO_GPU=1 bash gpu/capturar.sh a3a-curvas` | 🧠 |
| 7 | Cambiar una cosa, entrenar, comparar y anotar | `python3 diario.py anotar <base> <nova> --hipotese "…" --decisao manter` | 🧠 decide · ⚙️ compara |
| 8 | Si vas a enseñar un gesto, revisar licencia y archivo | `python3 licenca.py conferir <ficha.json>` y `python3 movimento.py conferir <arquivo.csv>` | ⚙️ · 🧠 lee los términos |
| 9 | Contar las caídas con empujones (tarjeta NVIDIA) | `TREINO_GPU=1 bash gpu/capturar.sh a8a-avaliar` | ⚙️ |
| 10 | Probar en el segundo simulador (clase 8 del curso) | manual | 🧠 |
| 11 | Llenar y revisar la ficha | `python3 ficha.py conferir ~/fth5/ficha.json` | 🧠 llena · ⚙️ exige |

La 🤖 IA puede ejecutar los pasos ⚙️ y explicar las respuestas, con el pedido del inicio de esta página.

**Para mantener el kit:** 🧠 cambia el código → ⚙️ `python3 exemplos/fabricar.py` rehace los ejemplos → ⚙️ `python3 testes/testar.py` verifica → 🧠 actualiza este README, el playbook y la guía en el mismo commit.

## Ver también

- [Entrena tu Humanoide](https://inematds.github.io/treine-seu-humanoide/guia/es/): qué trae cada modelo de fábrica y qué te deja enseñar tu versión.
- [Caminar](https://inematds.github.io/formacao-fth-locomocao-v72/) (FTH 1): qué son la política y la recompensa.

## Licencia

MIT. Las marcas mencionadas pertenecen a sus fabricantes. Proyecto independiente, sin vínculo con ellos.
