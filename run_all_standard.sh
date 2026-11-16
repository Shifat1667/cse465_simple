#!/bin/bash
# Runs the full standard experiment for one seed (baseline first because it is quick).
SEED=${1:-0}
python 06_train_baseline_ppo.py --preset standard --seed $SEED
python 05_train_simple.py --preset standard --seed $SEED
