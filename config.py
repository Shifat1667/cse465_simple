"""
Central settings for the whole project.

Two things live here:
  1. GAMES   - per-game settings (which Atari ROM, how to crop the screen).
  2. PRESETS - experiment sizes. "smoke" is a 2-minute test that proves the code
               runs. "standard" is the real experiment for your report.

You can override any preset value from the command line, e.g.
    python 05_train_simple.py --preset standard --budget 30000
"""

IMG_SIZE = 64        # frames are shrunk to 64x64 pixels (small = fast on a CPU)
FRAME_STACK = 4      # the model/agent sees the last 4 frames (gives motion information)
FRAME_SKIP = 4       # each agent step = 4 emulator frames (standard for Atari)

GAMES = {
    # crop = (top_row, bottom_row) of the 210x160 screen to keep. For Pong we drop the
    # scoreboard at the top and the border at the bottom, leaving the 160x160 play field.
    "Pong":     dict(env_id="ALE/Pong-v5",     crop=(34, 194)),
    "Freeway":  dict(env_id="ALE/Freeway-v5",  crop=None),
    "Breakout": dict(env_id="ALE/Breakout-v5", crop=None),
}

PRESETS = {
    # ~minutes: only checks that nothing crashes. Results are meaningless.
    "smoke": dict(
        init_steps=1500, budget=3000, iterations=2,
        wm_steps_first=150, wm_steps_next=100, wm_batch=32, wm_unroll=3,
        ppo_updates=3, n_sim_envs=16, horizon=16,
        eval_episodes=2, baseline_eval_every=1500,
    ),
    # the real experiment (see README for expected run time)
    "standard": dict(
        init_steps=10000, budget=50000, iterations=5,
        wm_steps_first=3000, wm_steps_next=1000, wm_batch=32, wm_unroll=4,
        ppo_updates=60, n_sim_envs=64, horizon=16,
        eval_episodes=5, baseline_eval_every=5000,
    ),
    # closer to the paper's 100K-interaction budget (slow on a laptop CPU)
    "full": dict(
        init_steps=10000, budget=100000, iterations=8,
        wm_steps_first=4000, wm_steps_next=1500, wm_batch=32, wm_unroll=4,
        ppo_updates=80, n_sim_envs=64, horizon=16,
        eval_episodes=5, baseline_eval_every=10000,
    ),
}
