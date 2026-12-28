git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
conda run --no-capture-output -n unitree_rl_mjlab python scripts/train.py Unitree-G1-Flat --env.scene.num-envs=4096 --agent.run-name=base && \
python3 ~/formacao-fth-treinar-kit/corrida.py "$(ls -td logs/rsl_rl/g1_velocity/*_base | head -1)"
