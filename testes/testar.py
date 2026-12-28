#!/usr/bin/env python3
"""Testes do kit: python3 testes/testar.py  (sem GPU, sem instalar nada, poucos segundos)"""
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "exemplos"))
import comum  # noqa: E402
import fabricar  # noqa: E402
import movimento  # noqa: E402
import plano  # noqa: E402
import queda  # noqa: E402
import terreno  # noqa: E402

C = "exemplos/corridas/"


def roda(*a):
    r = subprocess.run([sys.executable, *map(str, a)], cwd=RAIZ, capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout + r.stderr


class Comandos(unittest.TestCase):
    """cada linha: comando, código de saída, trecho que tem de aparecer"""
    CASOS = [
        (["maquina.py", "--ficha", "exemplos/maquinas/x86-nvidia.json"], 0, "TRILHA: TREINAR"),
        (["maquina.py", "--ficha", "exemplos/maquinas/driver-antigo.json"], 1, "atualize para 550"),
        (["maquina.py", "--ficha", "exemplos/maquinas/notebook-sem-gpu.json"], 1, "TRILHA: ACOMPANHAR"),
        (["maquina.py", "--ficha", "exemplos/maquinas/arm-nvidia.json"], 1, "não confirmado"),
        (["maquina.py", "--ficha", "nao-existe.json"], 1, "NÃO: não achei"),
        (["plano.py"], 0, "983.138.304"),
        (["plano.py", "--robos", "0"], 1, "NÃO:"),
        (["plano.py", "--passos-por-segundo", "0"], 1, "maior que zero"),
        (["corrida.py", C + "saudavel"], 0, "OK: corrida completa"),
        (["corrida.py", "exemplos"], 1, "NÃO: falta"),
        (["corrida.py", "nao-existe"], 1, "NÃO: não achei"),
        (["curvas.py", C + "saudavel"], 0, "VEREDITO: PLATÔ"),
        (["curvas.py", C + "colapso"], 1, "VEREDITO: COLAPSO"),
        (["curvas.py", C + "atalho"], 1, "VEREDITO: ATALHO"),
        (["curvas.py", C + "saudavel", "--curva", "nada"], 1, "NÃO: não existe a curva"),
        (["diario.py", "comparar", C + "saudavel", C + "mais-suave"], 0, "OK: uma mudança só (confirme"),
        (["diario.py", "comparar", C + "saudavel", C + "tres-mudancas"], 1, "NÃO: 3 mudanças"),
        (["diario.py", "comparar", C + "saudavel", C + "saudavel"], 1, "NÃO: nenhuma mudança"),
        (["licenca.py", "conferir", "exemplos/dados/aceno-proprio.json"], 0, "OK: pode treinar"),
        (["licenca.py", "conferir", "exemplos/dados/lafan1-estudo.json"], 0, "crédito: LAFAN1"),
        (["licenca.py", "conferir", "exemplos/dados/lafan1-produto.json"], 1, "não permite uso comercial"),
        (["licenca.py", "conferir", "exemplos/dados/bones-pessoa.json"], 1, "pessoa física"),
        (["terreno.py", "regra", "--velocidade", "0.3", "--andou", "3.5"], 0, "FICA"),
        (["terreno.py", "turma", "exemplos/turma.csv"], 0, "2,50 → 2,70"),
        (["queda.py", "exemplos/queda.csv"], 0, "EPISÓDIO ACABA no quadro 35"),
        (["queda.py", "exemplos/queda.csv", "--limite", "180"], 0, "EPISÓDIO SEGUE"),
        (["ficha.py", "conferir", "exemplos/fichas/completa.json"], 0, "OK: ficha completa"),
        (["ficha.py", "conferir", "exemplos/fichas/sem-prova.json"], 1, "NÃO: 7 ponto(s)"),
    ]

    def test_todos(self):
        with ThreadPoolExecutor(4) as fila:
            saidas = list(fila.map(lambda c: roda(*c[0]), self.CASOS))
        for (cmd, cod, trecho), (r, txt) in zip(self.CASOS, saidas):
            with self.subTest(" ".join(cmd)):
                self.assertEqual(r, cod, txt)
                self.assertIn(trecho, txt)
                self.assertNotIn("Traceback", txt)


class Leitura(unittest.TestCase):
    def test_eventos_ida_e_volta_e_arquivo_cortado(self):
        with tempfile.TemporaryDirectory() as t:
            arq = Path(t) / "events.out.tfevents.1"
            fabricar.eventos(arq, {"Train/mean_reward": [(0, -5.0), (300, 2.5)]})
            self.assertEqual(comum.ler_eventos(arq), {"Train/mean_reward": [(0, -5.0), (300, 2.5)]})
            arq.write_bytes(arq.read_bytes()[:-9])       # treino morto no meio da gravação
            self.assertEqual(comum.ler_eventos(arq), {"Train/mean_reward": [(0, -5.0)]})

    def test_crc_do_formato(self):
        self.assertEqual(fabricar.crc(b"123456789"), (((0xE3069283 >> 15) | (0xE3069283 << 17)) + 0xA282EAD8) & 0xFFFFFFFF)
        self.assertEqual(struct.unpack("<Q", fabricar.registro(b"abc")[:8])[0], 3)

    def test_yaml_com_lista_de_grupos(self):
        with tempfile.TemporaryDirectory() as t:
            y = Path(t) / "a.yaml"
            y.write_text("scene:\n  sensors:\n  - name: s1\n    campos: !!python/tuple\n    - f\n    - g\n  - name: s2\n    n: 3\n  num_envs: 4\nseed: 42\n")
            x = comum.ler_yaml_simples(y)
            self.assertEqual((x["scene.sensors.0.campos.1"], x["scene.sensors.1.n"], x["scene.num_envs"], x["seed"]), ("g", "3", "4", "42"))

    def test_checkpoints_em_ordem_de_numero(self):
        self.assertEqual([i for i, _ in comum.modelos(RAIZ / C / "saudavel")][-2:], [900, 1000])


class Contas(unittest.TestCase):
    def test_plano(self):
        passos, vida, salvos = plano.conta(4096, 10001)
        self.assertEqual((passos, salvos), (983138304, 101))
        self.assertAlmostEqual(vida / 86400, 227.58, places=1)
        self.assertEqual(plano.conta(64, 5)[2], 2)                # model_0.pt e model_4.pt

    def test_terreno(self):
        self.assertEqual([terreno.regra(1, 5), terreno.regra(1, 3), terreno.regra(0.3, 3.5), terreno.regra(0, 0)], [1, -1, 0, 0])
        self.assertAlmostEqual(terreno.degrau_cm(9), 10.0)

    def test_inclinacao(self):
        for g in (0, 45, 90, 180):
            m = __import__("math").radians(g) / 2
            q = [0, 0, 0, __import__("math").sin(m), 0, 0, __import__("math").cos(m)]
            self.assertAlmostEqual(queda.inclinacao(q), g, places=3)


class Movimento(unittest.TestCase):
    def test_aceno_e_defeitos(self):
        qs = movimento.aceno()
        self.assertEqual((len(qs), len(qs[0]), len(movimento.JUNTAS)), (181, 36, 29))
        self.assertEqual(movimento.conferir(qs, 30)[0], [])
        grau = [q[:7] + [x * 57.3 for x in q[7:]] for q in qs]
        self.assertTrue(any("grau" in e for e in movimento.conferir(grau, 30)[0]))
        cm = [[x * 100 for x in q[:3]] + q[3:] for q in qs]
        self.assertTrue(any("centímetro" in e for e in movimento.conferir(cm, 30)[0]))
        self.assertTrue(movimento.conferir([q[:-1] for q in qs], 30)[0])
        self.assertTrue(movimento.conferir([q[:7] + [float("nan")] + q[8:] for q in qs], 30)[0])


class Avaliar(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(RAIZ / "gpu"))
        import avaliar
        self.a = avaliar

    def filme(self, *passos):
        it = iter(passos)
        return lambda: next(it)

    def test_conta_so_o_primeiro_episodio_de_cada_robo(self):
        # robô 0 cai no passo 2 (e de novo no 3); robô 1 chega ao fim no 3; robô 2 não acaba
        f = self.filme(([0, 0, 0], [0, 0, 0], {1}), ([1, 0, 0], [0, 0, 0], set()), ([1, 1, 0], [0, 1, 0], {0, 1}),
                       ([0, 1, 0], [0, 0, 0], {0, 2}))
        self.assertEqual(self.a.contar(f, 3, 4), (1, 2))  # os empurrões do robô 0 vieram depois da queda

    def test_empurrado_que_cai_em_seguida_conta(self):
        # 10 robôs: todos empurrados no passo 2; metade cai no passo 3, antes de qualquer prazo
        cai, zero = [1] * 5 + [0] * 5, [0] * 10
        f = self.filme((zero, zero, set()), (zero, zero, set(range(10))), (cai, zero, set()), (zero, zero, set()))
        self.assertEqual(self.a.contar(f, 10, 4), (5, 10))

    def test_quem_cai_antes_do_empurrao_nao_conta_como_empurrado(self):
        f = self.filme(([0] * 10, [0] * 10, set()), ([1] * 10, [0] * 10, set(range(10))))
        self.assertEqual(self.a.contar(f, 10, 1001), (10, 0))
        prova = self.a.trecho([1, 2, 3], 10, 30, 0)
        self.assertIs(prova["empurrao"], False)
        self.assertIs(self.a.trecho([1, 2, 3], 10, 11, 19)["empurrao"], False)
        self.assertIs(self.a.trecho([1, 2, 3], 10, 4, 20)["empurrao"], True)
        import ficha
        f = json.loads((RAIZ / "exemplos/fichas/completa.json").read_text())
        erros = ficha.conferir({**f, "prova_sim": prova}, RAIZ / "exemplos/fichas")[0]
        self.assertEqual(erros, ["prova_sim: faltou testar com empurrão"])

    def test_anotar_empurra_igual_e_guarda_os_robos(self):
        class Ids(list):
            tolist = list.copy
        feitos, anotados = [], set()

        def empurra(env, env_ids, velocity_range):
            feitos.append((env_ids, velocity_range))
        empurra.recompute = "marca do treinador"
        termo = SimpleNamespace(func=empurra)
        self.a.anotar_empurroes(termo, anotados)
        env = SimpleNamespace(num_envs=4)
        termo.func(env, Ids([1, 3]), velocity_range=5)
        self.assertEqual((anotados, feitos), ({1, 3}, [([1, 3], 5)]))
        self.assertEqual(termo.func.recompute, "marca do treinador")
        termo.func(env, None, velocity_range=5)
        self.assertEqual(anotados, {0, 1, 2, 3})


class Honestidade(unittest.TestCase):
    def test_toda_corrida_de_exemplo_avisa(self):
        for d in (RAIZ / "exemplos/corridas").iterdir():
            self.assertTrue((d / comum.MARCA_FABRICADO).exists(), d)
        self.assertIn("FABRICADA", roda("curvas.py", C + "saudavel")[1])

    def test_gpu_desligada_nao_instala(self):
        r = subprocess.run(["bash", "gpu/capturar.sh"], cwd=RAIZ, capture_output=True, text=True, timeout=20,
                           env={"PATH": "/usr/bin:/bin", "HOME": "/nao-existe"})
        self.assertEqual(r.returncode, 0)
        self.assertIn("nada foi instalado", r.stdout)

    def test_diario_e_ficha_nao_escrevem_por_cima(self):
        with tempfile.TemporaryDirectory() as t:
            d, f = Path(t) / "d.md", Path(t) / "f.json"
            args = ["diario.py", "anotar", C + "saudavel", C + "mais-suave", "--decisao", "manter", "--diario", d, "--hipotese"]
            self.assertEqual(roda(*args, "teste")[0], 1)
            for _ in range(2):
                self.assertEqual(roda(*args, "punir mais o tranco deve suavizar o passo")[0], 0)
            self.assertEqual(d.read_text().count("action_rate_l2"), 2)
            self.assertEqual([roda("ficha.py", "modelo", f)[0] for _ in range(2)], [0, 1])
            json.loads(f.read_text())


if __name__ == "__main__":
    unittest.main(verbosity=1)
