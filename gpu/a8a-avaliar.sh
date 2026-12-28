git -C ~/formacao-fth-treinar-kit checkout -q main
cd ~/unitree_rl_mjlab
C=$(ls -td logs/rsl_rl/g1_velocity/*_base | head -1)
conda run --no-capture-output -n unitree_rl_mjlab python ~/formacao-fth-treinar-kit/gpu/avaliar.py Unitree-G1-Flat "$(ls -t "$C"/model_*.pt | head -1)"
