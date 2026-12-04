# Model-Based Reinforcement Learning for Atari Using SimPLe

**CSE465 project · SimPLe-lite** — a small-scale, CPU-friendly version of
**"Model-Based Reinforcement Learning for Atari" (Kaiser et al., ICLR 2020)**.
Default game: **Pong**.

## Team

| Name | Student ID | GitHub |
|---|---|---|
| Foysal Hasan Shifat | 2222347042 | [@Shifat1667](https://github.com/Shifat1667) |
| Marzia Hossain | 2222465642 | [@Marziaoeshe](https://github.com/Marziaoeshe) |

<p>
  <a href="https://github.com/Shifat1667"><img src="https://github.com/Shifat1667.png" width="80" alt="Foysal Hasan Shifat" /></a>
  &nbsp;&nbsp;
  <a href="https://github.com/Marziaoeshe"><img src="https://github.com/Marziaoeshe.png" width="80" alt="Marzia Hossain" /></a>
</p>

Both authors contributed to the implementation, experiments, analysis, and final report.
See [`CONTRIBUTORS.md`](CONTRIBUTORS.md) for details.

**Research question:** can a *small* neural-network World Model help an agent learn Atari
more sample-efficiently than normal model-free PPO, given the *same number of real game
interactions*?

> **Project status (December 2026).** The pipeline is complete and all artefacts in
> `results/` were produced by the scripts here. The experiment itself is **one seed** at a
> **30,000-step, 3-iteration** budget (`--budget 30000 --iterations 3`). The `standard`
> preset defaults to 50,000 steps / 5 iterations, but that run has **not** been made.
> Phase 9 (seeds 1–2) is still outstanding. See §6 for the measured numbers and §7 for the
> limitations.

---------------------------------------------------------------------------------------

## 1. The idea in plain language

* **Normal RL (model-free PPO)** learns by playing the real game many, many times. Pong
  needs millions of frames before PPO gets good.
* **Model-based RL (SimPLe)** first *watches* some real gameplay and trains a neural
  network, the **World Model**, to predict "given the last 4 screens and the button I
  press, what will the next screen look like and will I get a point?"
  After that the agent can **practise inside the World Model's imagination** (thousands
  of imagined games cost no real interaction), then go back to the real game for a bit of
  fresh data, retrain the World Model, and repeat.

```
                    ┌──────────────────────── repeat N iterations ────────────────────────┐
  random play       │                                                                      │
  in REAL game ──►  │  REAL DATA  ──train──►  WORLD MODEL  ◄── imagined frames/rewards ──┐ │
  (init_steps)      │  (frames,actions,        (CNN predicts                             │ │
                    │   rewards)               next frame+reward)                        │ │
                    │      ▲                                                  ┌─────────┴─┴──┐
                    │      │ collect more real data (COUNTED as real steps)   │ PPO agent    │
                    │      └──────────────── REAL game ◄──── actions ──────── │ (learns in   │
                    │                                                         │  imagination)│
                    └─────────────────────────────────────────────────────────┴──────────────┘

  Baseline:  PPO agent  ◄──►  REAL game   (same network, same PPO settings, same real-step budget)
```

**Real-interaction budget (the fairness rule).** Every step played in the real game *to
collect training data* counts. Model-based = random data + data collected after each
iteration. Baseline = every step PPO plays. Both get the same total (`--budget`).
Evaluation games used only to *report* a score are not counted for either method.

## 2. What is in the folder

```
cse465_simple/
├── README.md                    <- this guide
├── requirements.txt
├── config.py                    <- game settings + experiment presets (smoke / standard / full)
├── src/
│   ├── atari_env.py             MODULE 1  real Atari wrapper (64x64 grey, 4-frame stack)
│   ├── data.py                  gameplay dataset (replay buffer)
│   ├── collect.py               play the real game and record data
│   ├── world_model.py           MODULE 2  the neural-network World Model + training + metrics
│   ├── learned_env.py           MODULE 3  imagined game (Gymnasium-compatible)
│   ├── ppo.py                   MODULE 4/5 PPO from scratch (used by BOTH methods)
│   └── utils.py                 helpers, real-game evaluation
├── 01_check_setup.py            Phase 2   check installation
├── 02_collect_data.py           Phase 3   collect random gameplay
├── 03_train_world_model.py      Phase 4   train the World Model
├── 04_evaluate_world_model.py   Phase 5   how good are its predictions?
├── 08_test_learned_env.py       Phase 6   test the imagined environment
├── 05_train_simple.py           Phase 6+7 full SimPLe loop (PPO in the World Model)
├── 06_train_baseline_ppo.py     Phase 8   model-free PPO baseline
├── 07_compare_results.py        Phase 9+10 graphs + tables
├── data/  models/  results/     created automatically
```

## 3. Installation (Phase 2)

Use Python **3.10 – 3.13** (this run used Python 3.13.17, PyTorch 2.15.0+cpu, Gymnasium 1.4.0,
ale-py 0.12). Open a terminal in the project folder:

```bash
python -m venv venv
# Windows:        venv\Scripts\activate
# macOS / Linux:  source venv/bin/activate

# 1) PyTorch, CPU version (small download). On a laptop WITHOUT an NVIDIA GPU use:
pip install torch --index-url https://download.pytorch.org/whl/cpu
# 2) everything else
pip install gymnasium ale-py numpy matplotlib pandas tabulate opencv-python-headless
```

`ale-py` ships the Atari games (no separate ROM download needed in recent versions).

```bash
python 01_check_setup.py --game Pong
```
Expected: version numbers, `Game: Pong | actions: 6 | observation: (4, 64, 64)`, a random-play
speed (hundreds to thousands of steps/second) and `SETUP OK`. It also saves
`results/observation_example.png`, which shows what the AI "sees".

*Troubleshooting:* `ModuleNotFoundError: ale_py` → `pip install ale-py`.
`Namespace ALE not found` → make sure ale-py is installed in the *same* venv you activated.
`torch` install very slow → you forgot the `--index-url .../cpu` part.

## 4. Running the experiment, step by step

**Always run one phase, read its output, then continue.** All commands run in the project folder.

### Quick 3-minute test of the whole pipeline (recommended first)
```bash
python 05_train_simple.py --preset smoke --tag _smoke
python 06_train_baseline_ppo.py --preset smoke
```
Numbers from this are meaningless; it only proves nothing crashes.

### Phase 3 – collect random gameplay
```bash
python 02_collect_data.py --game Pong --steps 10000
```
Output: `Collected 10000 transitions in ~12 episodes`, reward counts, and the **random-policy
score** (about −20.6 on Pong). Saves `data/Pong_random_seed0.npz`.
Note how *rare* rewards are (a few hundred −1, only a handful of +1): random play almost
never scores. This is exactly why SimPLe collects more data *with the improving policy*.

### Phase 4 – train the World Model
```bash
python 03_train_world_model.py --game Pong --steps 3500 --unroll 4
```
(The Phase 4/5 scripts train a stand-alone World Model on the random data. The SimPLe loop in script 05 trains its own World Model on the growing dataset.)
Takes ~17 minutes on a 2-core CPU. Watch the `frame` and `reward` losses go down. At the end it
prints validation metrics on *held-out games* and saves `models/Pong_worldmodel.pt`.
Optional uncertainty-aware version: add `--stochastic --tag _stoch`.

### Phase 5 – check the predictions
```bash
python 04_evaluate_world_model.py --game Pong
```
It saves `results/Pong_wm_quality.png`: a graph of prediction error against how many steps
the model imagines in a row, plus REAL vs. IMAGINED frames side by side. **Look at the
picture** – this is the honest answer to "does the World Model work?". Use it in your report
(including where it fails).

### Phase 6 – check the imagined environment
```bash
python 08_test_learned_env.py --game Pong
```
Expected: `gymnasium check_env: PASSED`, a random agent playing a short imagined game, and
the imagination speed.

### Phases 6+7 – the SimPLe loop (train PPO in the World Model)
```bash
python 05_train_simple.py --game Pong --preset standard --seed 0
```
Per iteration it prints WM validation error, the PPO return in imagination, and the
**real game score** of the current policy. It writes `results/Pong_simple_seed0.csv`.

### Phase 8 – model-free PPO baseline (same real-step budget)
```bash
python 06_train_baseline_ppo.py --game Pong --preset standard --seed 0
```
Writes `results/Pong_baseline_seed0.csv`.

### Phase 9 – more seeds (important, not yet done in this repository)
One run proves little – RL is noisy. Repeat with seeds 1 and 2 for **both** scripts:
```bash
python 05_train_simple.py --preset standard --seed 1
python 06_train_baseline_ppo.py --preset standard --seed 1
```
(`02_collect_data.py` is only needed once; script 05 collects its own random data for other seeds.)

**Status: only seed 0 is checked in.** The results in §6 are therefore a single-seed
run and cannot separate a method effect from initialisation noise. Running seeds 1–2 is
the highest-value remaining work.

### Phase 10 – graphs and tables
```bash
python 07_compare_results.py --game Pong
```
Creates in `results/`: `Pong_learning_curves.png` (score vs. real interactions, mean ± std
over seeds), `Pong_comparison_table.md/.csv` (final score, real interactions, training time),
`Pong_wm_error_over_iterations.png`.

## 5. Presets and how long things take

Measured on a 2-core CPU, no GPU (a typical laptop is similar or faster):

| preset | real-step budget | what it is for | rough time (one seed, both methods) |
|---|---|---|---|
| `smoke` | 3,000 | does the code run? | ~3 min |
| `standard` | 50,000 | main experiment | ~50 min (SimPLe-lite ≈ 46 min, baseline ≈ 3 min) |
| `full` | 100,000 | paper-sized budget | several hours |

* World Model training: about 0.3 s per update. Imagination: ~1,500 imagined steps/s
  for 64 parallel imagined games. PPO on the real game: a few thousand real steps per
  minute including network updates.
* **A GPU is not required.** It would speed up World Model training by roughly 10×; if you
  want `full` with several seeds, a free Google Colab GPU is a sensible option.
* Any value can be overridden, e.g. `--budget 30000 --iterations 4 --horizon 16`.

> **Which budget do the checked-in results use?** The results in §6 were produced with
> `--budget 30000 --iterations 3`, overriding the `standard` preset (50,000 / 5). On this
> machine that took ≈ 57.7 min for SimPLe-lite and ≈ 1.3 min for the baseline. `config.py`
> still defines `standard` as 50,000; the two are not the same run.

## 6. Results from the run in this repository (Pong, 1 seed, 30,000 real steps)

These are the actual logs under `results/`. The run used
`--preset standard --budget 30000 --iterations 3`, i.e. it overrides the preset's
default 50,000 / 5. **Your numbers will differ** – re-run, preferably with 3 seeds, and
use *your own* numbers.

Two caveats to keep in view:
* this is **one seed**, so it cannot separate a method effect from initialisation noise;
* each checkpoint is **5 evaluation games**, and Pong scores are integers from −21 to +21.

**World Model quality (held-out games, 90 / 10 episode split).**
* Changed-pixel MSE **0.0033 vs 0.0236** for copy-last-frame: **7.2× better** on the
  ball/paddle pixels. All-pixel MSE is 0.000103 vs 0.000235 (2.3×); PSNR 39.9 dB.
* Reward prediction (−1/0/+1), one step ahead: precision **0.94**, recall **1.00**,
  accuracy **99.85 %**. The dataset contains only 4 positive rewards, so the +1 class is
  effectively untested.
* Imagining many steps in a row: object error grows from 0.0063 at step 1 to 0.0241 at
  step 50, and the margin over copy-last-frame falls from **2.7× to 1.3×**. Open-loop
  reward recall over 50 steps is **28.6 %**. This is why the imagination horizon is 16.

**Agent performance (mean score over 5 real games per checkpoint):**

| Method | Real interactions | Score at 10k | 20k | 30k | Training time |
|---|---|---|---|---|---|
| Random policy | 0 | −20.64 (11 games) | | | |
| Model-free PPO | 30,000 | −20.4 | −20.4 | −20.4 | ≈ 1.3 min |
| SimPLe-lite (PPO in World Model) | 30,000 | −21.0 | −20.2 | −20.6 | ≈ 57.7 min |

**Honest interpretation:** at 30,000 real steps *neither* method has learned to play Pong
– both sit on the random-policy floor (≈ −20.6), and the 0.2-point gap at 30k is well
inside the noise of 5 evaluation games. The model-based arm also costs **≈ 44× more
wall-clock time** (57.7 vs 1.3 min). So this run gives **no evidence that the small World
Model improves sample efficiency on Pong**, and it is not powered to show a difference
either way. The World Model itself does work (7.2× better than copy-last-frame on moving
pixels), but the agent trained in imagination did not become better in the real game.

Likely reasons: (a) the random data holds only ~4 scoring events, so early imagined games
barely contain "hit the ball" situations; (b) imagination is faithful for only ~10–15
steps, and reward recall over 50 steps is 29 %; (c) 3 iterations is far smaller than the
paper's 15; (d) Pong needs a very precise ball model, which is hard at 64×64 with a
0.7M-parameter network. That is a legitimate finding for a small-scale replication.

Ideas for a stronger signal: run **seeds 1 and 2** (Phase 9), switch to
`--game Freeway` (dense rewards and real headroom at this budget), sweep `--horizon`, or
use `--preset full`.

*Other games:* `Freeway` and `Breakout` were only **smoke-tested** (the pipeline runs end
to end); no full experiments were run on them.

## 7. Design choices and honest limitations (write these in your report)

| Paper (SimPLe) | This project | Why / consequence |
|---|---|---|
| 210×160 RGB frames, 256-way pixel softmax | **64×64 grey** frames, regression loss | 20× cheaper; the Pong ball is only ~1 pixel |
| Large video model (~tens of M params) | **0.7 M-param conv U-Net** | CPU budget; less accurate predictions |
| Stochastic model: discrete latent bits + LSTM prior | Optional (`--stochastic`) discrete latent with a feed-forward prior, **no LSTM** | simpler; Pong with no sticky actions is almost deterministic |
| 15 iterations, 100K real steps | 3 iterations, 30K in the reported run (preset `standard` is 5 / 50K) | laptop time |
| Imagined rollouts of 50 steps from real frames | Same idea, but **16 steps** (`--horizon`) | our smaller model stays faithful for ~10-15 steps, then objects blur (see figure) |
| Rainbow/PPO baselines from other papers | Our own PPO baseline with identical network and settings | cleaner comparison |
| Many seeds | 3 seeds recommended | still small; report mean ± std |

Training tricks we added and why (all standard):
* **Predict the change** between frames, not the whole frame (static background is free).
* **10× pixel-loss weight on changed pixels**, otherwise "nothing moves" looks accurate.
* **Unrolled training** (the model learns from its own earlier predictions for `--unroll`
  steps) – without it we measured imagined games collapsing into noise within ~10 steps.
* **Oversampling reward events**, because rewards are very rare.
* Clipping/quantising predicted pixels, replacing NaNs, and limiting imagined games to a
  short horizon so errors cannot accumulate indefinitely (the invalid-prediction handling).

Known limitations you should state honestly:
1. **Pong is hard for this approach.** The ball is tiny and rewards are rare; model-based
   Pong needs a good ball model. Pong is chosen as the default because the proposal prefers it;
   `--game Freeway` and `--game Breakout` run with the same code (smoke-tested only).
2. **Compounding error:** the further the World Model imagines, the less faithful it gets
   (see `Pong_wm_quality.png`). The agent can learn to *exploit* model mistakes ("reward
   hacking") and score well in imagination but not in the real game. The imagined return
   printed in script 05 versus the real score shows this gap.
3. **Small budgets and few seeds.** The checked-in results are **one seed** at 30,000
   steps and 5 evaluation games per checkpoint; seeds 1–2 were not run. A result of "no
   significant difference" or even "the baseline wins" is a legitimate finding; report
   whatever you measure. Never edit numbers.
4. Frame-skip 4, no sticky actions and a deterministic start make the game simpler than the
   paper's setting.
5. Evaluation uses 5 games per checkpoint; Pong scores are noisy.

## 8. Where each requirement of the project is satisfied (for your viva)

| Requirement | File |
|---|---|
| World Model is a trained neural network | `src/world_model.py`, `03_train_world_model.py` |
| Learned environment uses *its predictions* | `src/learned_env.py` (calls `model.imagine`) – no emulator inside |
| PPO trains on imagined experience | `05_train_simple.py` → `ppo.step(env=BatchedLearnedEnv …)` |
| Baseline trains on the real game | `06_train_baseline_ppo.py` → `RealVecEnv` |
| Same real-interaction budget | `--budget`; real steps are logged in the CSVs |
| No fabricated numbers | `07_compare_results.py` only reads logs written by the training scripts |

## 9. Suggested report structure
1. Introduction & research question  2. SimPLe summary (from the paper)  3. Our architecture
(diagram above)  4. World Model details + prediction quality (figure from Phase 5, including
failure cases)  5. Experimental setup (budget, seeds, hyper-parameters from `config.py`,
`src/ppo.py`)  6. Results (learning-curve figure + table)  7. Discussion: why/why not does
it help, imagined-vs-real gap, compounding error  8. Limitations & future work (bigger
model, LSTM stochastic latent, more iterations, more games)  9. References (Kaiser et al. 2020;
Schulman et al. 2017 PPO).

## 10. How this repository meets the project proposal

| Proposal deliverable | Where it is |
|---|---|
| 1. Working small-scale SimPLe implementation | 8 driver scripts (`01`–`08`) + `src/` modules; the `smoke` preset runs end to end |
| 2. Trained model predicting next frame and reward | `models/Pong_worldmodel.pt`; 712,388 parameters; metrics in §6 |
| 3. PPO agent trained in the learned model | `05_train_simple.py` → `models/Pong_simple_policy_seed0.pt` |
| 4. Comparison with model-free PPO | `06_train_baseline_ppo.py`; both arms use the same `src/ppo.py` and hyper-parameters |
| 5. Score and sample-efficiency at equal real interactions | `results/Pong_comparison_table.md` — 30,000 steps per arm |
| 6. Graphs and analysis | `results/Pong_learning_curves.png`, `Pong_wm_quality.png`, `Pong_wm_error_over_iterations.png`, plus the final report |
| 7. Source code and final report | this repository + `CSE465_Final_Report.pdf` (and the editable `CSE465_Final_Report.docx`) |

The final formal report is `CSE465_Final_Report.pdf`. It is generated from
`make_final_report.py` (the Word document) and `make_final_report_pdf.py` (the PDF,
built directly with ReportLab so it never needs Microsoft Word). The earlier
assessment-style PDF is kept as `CSE465_SimPLe-lite_Report.pdf`.

Deliverable 5 is reported honestly but is the weakest of the seven: one seed, one game,
and no measurable improvement over the baseline. See §6 and the report's Section 9 for
what would be needed to make the sample-efficiency claim.
