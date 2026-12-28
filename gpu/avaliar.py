#!/usr/bin/env python3
"""avaliar.py — conta quedas em vários episódios, com empurrão, e devolve o trecho prova_sim da ficha.

Na máquina com GPU, dentro de ~/unitree_rl_mjlab e no ambiente dele:
  python ~/formacao-fth-treinar-kit/gpu/avaliar.py Unitree-G1-Flat <model_….pt>

São 10 robôs por semente e 3 sementes: 30 episódios de até 20 s. Usa a tarefa de TREINO, que empurra o robô a cada
5 ou 6 segundos (o play.py tira o empurrão). Conta só o primeiro episódio de cada robô: caiu ou chegou ao fim.
Robô que cai antes do primeiro empurrão não foi testado com empurrão. Por isso o roteiro anota cada empurrão na hora em
que o treinador o aplica, robô por robô, e a ficha só recebe "empurrao": true se 20 ou mais levaram um.
Escrito a partir do scripts/play.py do unitree_rl_mjlab 9a8e131 e conferido no código em 28/12/2026; ainda não rodado
pelo INEMA. A contagem (função contar) tem teste em testes/testar.py.
"""
import argparse
import functools
import json
import sys

MINIMO_EMPURRADOS = 20


def anotar_empurroes(termo, anotados):
    """Troca a função do evento push_robot por uma que anota em quais robôs o empurrão caiu e depois empurra igual."""
    empurra = termo.func

    @functools.wraps(empurra)
    def empurra_e_anota(env, env_ids, **resto):
        anotados.update(range(env.num_envs) if env_ids is None else env_ids.tolist())
        return empurra(env, env_ids, **resto)
    termo.func = empurra_e_anota


def contar(passo, robos, max_passos):
    """passo() → (acabou, tempo_esgotado, empurrados): duas listas, uma posição por robô, e os robôs empurrados no passo.

    Devolve (quantos caíram, quantos levaram empurrão), só no 1º episódio de cada robô. No treinador o empurrão vem
    depois da conferência de queda: quem acabou neste passo já tinha caído, e esse empurrão não conta.
    """
    quedas, empurrados, abertos = 0, set(), set(range(robos))
    for _ in range(max_passos):
        acabou, tempo, agora = passo()
        for i in list(abertos):
            if acabou[i]:
                abertos.discard(i)
                quedas += not tempo[i]
        empurrados |= abertos & set(agora)
        if not abertos:
            break
    return quedas, len(empurrados)


def trecho(sementes, robos, quedas, empurrados):
    """O prova_sim da ficha. "empurrao" só é true com 20 ou mais episódios que levaram empurrão."""
    return {"episodios": robos * len(sementes), "sementes": sementes, "quedas": quedas,
            "empurrao": empurrados >= MINIMO_EMPURRADOS}


def uma_semente(tarefa, modelo, semente, robos, device):
    from dataclasses import asdict
    from pathlib import Path

    import torch
    from mjlab.envs import ManagerBasedRlEnv
    from mjlab.rl import MjlabOnPolicyRunner, RslRlVecEnvWrapper
    from mjlab.tasks.registry import load_env_cfg, load_rl_cfg, load_runner_cls
    sys.path.insert(0, "scripts")
    from play import load_saved_agent_config

    env_cfg = load_env_cfg(tarefa)
    env_cfg.scene.num_envs, env_cfg.seed = robos, semente
    if "push_robot" not in env_cfg.events:
        sys.exit("NÃO: esta tarefa não empurra o robô; a prova pede empurrão")
    anotados = set()
    anotar_empurroes(env_cfg.events["push_robot"], anotados)
    cfg = load_saved_agent_config(Path(modelo), asdict(load_rl_cfg(tarefa)))
    env = RslRlVecEnvWrapper(ManagerBasedRlEnv(cfg=env_cfg, device=device), clip_actions=cfg["clip_actions"])
    try:
        runner = (load_runner_cls(tarefa) or MjlabOnPolicyRunner)(env, cfg, device=device)
        runner.load(modelo, load_cfg={"actor": True}, strict=True, map_location=device)
        politica = runner.get_inference_policy(device=device)
        estado = {"obs": env.get_observations()}

        def passo():
            anotados.clear()
            with torch.inference_mode():
                estado["obs"], _, acabou, extras = env.step(politica(estado["obs"]))
            return acabou.tolist(), extras["time_outs"].tolist(), set(anotados)
        return contar(passo, robos, int(env.max_episode_length) + 1)
    finally:
        env.close()


def main():
    p = argparse.ArgumentParser(description="conta quedas com empurrão, em 3 sementes")
    p.add_argument("tarefa")
    p.add_argument("modelo")
    p.add_argument("--robos", type=int, default=10, help="episódios por semente")
    p.add_argument("--sementes", type=int, nargs="+", default=[1, 2, 3])
    a = p.parse_args()
    import torch
    from mjlab.utils.torch import configure_torch_backends
    import mjlab.tasks  # noqa: F401
    import src.tasks  # noqa: F401
    configure_torch_backends()
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    quedas = empurrados = 0
    for s in a.sementes:
        q, e = uma_semente(a.tarefa, a.modelo, s, a.robos, device)
        quedas, empurrados = quedas + q, empurrados + e
        print(f"semente {s}: {q} queda(s) em {a.robos} episódios; {e} com empurrão")
    t = trecho(a.sementes, a.robos, quedas, empurrados)
    print(f"levaram empurrão: {empurrados} de {t['episodios']}")
    if not t["empurrao"]:
        print(f"ATENÇÃO: só {empurrados} com empurrão; a ficha pede {MINIMO_EMPURRADOS}. Se os outros caíram antes, volte às curvas.")
    print("cole em prova_sim, na ficha:")
    print(json.dumps(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
