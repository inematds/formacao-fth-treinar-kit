git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
python3 ~/formacao-fth-treinar-kit/movimento.py gerar ~/fth5/aceno.csv
conda run --no-capture-output -n unitree_rl_mjlab python scripts/csv_to_npz.py --robot g1 --input-file ~/fth5/aceno.csv --output-name aceno.npz --input-fps 30 --output-fps 50 && \
conda run --no-capture-output -n unitree_rl_mjlab python scripts/train.py Unitree-G1-Tracking-No-State-Estimation --motion_file=src/assets/motions/g1/aceno.npz --env.scene.num-envs=4096 --agent.run-name=aceno && \
python3 ~/formacao-fth-treinar-kit/corrida.py "$(ls -td logs/rsl_rl/g1_tracking/*_aceno | head -1)"
