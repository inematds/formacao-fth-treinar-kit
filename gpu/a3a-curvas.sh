git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
C=$(ls -td logs/rsl_rl/g1_velocity/*_base | head -1)
python3 ~/formacao-fth-treinar-kit/curvas.py "$C"
conda run --no-capture-output -n unitree_rl_mjlab python scripts/play.py Unitree-G1-Flat --checkpoint_file="$(ls -t "$C"/model_*.pt | head -1)"
