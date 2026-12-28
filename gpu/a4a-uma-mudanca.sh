git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
sed -i 's/func=mdp.action_rate_l2, weight=-0.05/func=mdp.action_rate_l2, weight=-0.1/' src/tasks/velocity/velocity_env_cfg.py
grep -n 'action_rate_l2, weight=-0.1' src/tasks/velocity/velocity_env_cfg.py && \
conda run --no-capture-output -n unitree_rl_mjlab python scripts/train.py Unitree-G1-Flat --env.scene.num-envs=4096 --agent.run-name=mais-suave && \
python3 ~/formacao-fth-treinar-kit/diario.py comparar "$(ls -td logs/rsl_rl/g1_velocity/*_base | head -1)" "$(ls -td logs/rsl_rl/g1_velocity/*_mais-suave | head -1)"
git checkout src/tasks/velocity/velocity_env_cfg.py
