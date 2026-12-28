git clone https://github.com/unitreerobotics/unitree_rl_mjlab.git ~/unitree_rl_mjlab
cd ~/unitree_rl_mjlab && git checkout -q 9a8e131
conda create -y -n unitree_rl_mjlab python=3.11
conda run --no-capture-output -n unitree_rl_mjlab pip install -e .
conda run --no-capture-output -n unitree_rl_mjlab python scripts/list_envs.py --keyword G1
