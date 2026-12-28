cd ~/unitree_rl_mjlab
conda run --no-capture-output -n unitree_rl_mjlab python scripts/train.py Unitree-G1-Flat --env.scene.num-envs=64 --agent.max-iterations=5 --agent.run-name=fumaca && \
ls logs/rsl_rl/g1_velocity/*_fumaca/model_4.pt
