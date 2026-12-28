git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
conda run --no-capture-output -n unitree_rl_mjlab python scripts/train.py Unitree-G1-Rough --env.scene.num-envs=4096 --agent.run-name=terreno && \
python3 ~/formacao-fth-treinar-kit/curvas.py "$(ls -td logs/rsl_rl/g1_velocity/*_terreno | head -1)" --curva Curriculum/terrain_levels
