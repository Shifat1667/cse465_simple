"""
PHASES 9+10 - Compare the two methods and make graphs + tables from the REAL logs.
Run:  python 07_compare_results.py --game Pong
Reads : results/Pong_simple_seed*.csv, results/Pong_baseline_seed*.csv, results/Pong_random_baseline.json
Creates: results/Pong_learning_curves.png, results/Pong_comparison_table.md/.csv, results/Pong_wm_error_over_iterations.png
"""
import argparse, glob, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.utils import RESULT_DIR, load_json


def load(game, name, tag=""):
    files = sorted(glob.glob(os.path.join(RESULT_DIR, f"{game}_{name}{tag}_seed*.csv")))
    return [pd.read_csv(f) for f in files]


def curve(dfs):
    """Mean/std of eval score across seeds at each real-step checkpoint."""
    allr = pd.concat([d[["real_steps", "eval_mean"]].assign(seed=i) for i, d in enumerate(dfs)])
    g = allr.groupby("real_steps")["eval_mean"].agg(["mean", "std", "count"]).reset_index().fillna(0)
    return g


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--game", default="Pong")
    p.add_argument("--simple_tag", default="")
    a = p.parse_args()
    sm, bl = load(a.game, "simple", a.simple_tag), load(a.game, "baseline")
    if not sm or not bl:
        raise SystemExit("Need results from BOTH 05_train_simple.py and 06_train_baseline_ppo.py first.")
    rand = None
    rp = os.path.join(RESULT_DIR, f"{a.game}_random_baseline.json")
    if os.path.exists(rp): rand = load_json(rp)["mean"]

    cs, cb = curve(sm), curve(bl)
    plt.figure(figsize=(7, 4.2))
    for c, name, col in [(cb, f"Model-free PPO ({len(bl)} seed{'s' if len(bl)>1 else ''})", "tab:blue"),
                         (cs, f"SimPLe-lite: PPO in World Model ({len(sm)} seed{'s' if len(sm)>1 else ''})", "tab:orange")]:
        plt.plot(c["real_steps"], c["mean"], "o-", color=col, label=name)
        plt.fill_between(c["real_steps"], c["mean"] - c["std"], c["mean"] + c["std"], color=col, alpha=0.2)
    if rand is not None: plt.axhline(rand, color="gray", ls="--", label="Random policy")
    plt.xlabel("Real game interactions (agent steps)"); plt.ylabel(f"{a.game} score (real game)")
    plt.title("Sample efficiency: score vs. real interactions"); plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, f"{a.game}_learning_curves.png"), dpi=140)

    lo = max(d["real_steps"].min() for d in sm + bl)      # compare on the range both methods cover
    hi = min(d["real_steps"].max() for d in sm + bl)
    grid = np.linspace(lo, hi, 200)

    def summarize(dfs, name):
        last = [d.iloc[-1] for d in dfs]
        fin = np.array([l["eval_mean"] for l in last])
        best = np.array([d["eval_mean"].max() for d in dfs])
        auc = np.array([np.interp(grid, d["real_steps"], d["eval_mean"]).mean() for d in dfs])   # mean score over the common range
        return {"Method": name, "Seeds": len(dfs),
                "Real interactions": int(np.mean([l["real_steps"] for l in last])),
                "Final score (mean)": f"{fin.mean():.2f}", "Final score (std over seeds)": f"{fin.std():.2f}",
                "Best checkpoint (mean)": f"{best.mean():.2f}", f"Mean score over {int(lo)}-{int(hi)} steps": f"{auc.mean():.2f}",
                "Training time (min)": f"{np.mean([l['total_seconds'] for l in last])/60:.1f}"}
    rows = [summarize(bl, "Model-free PPO"), summarize(sm, "SimPLe-lite (PPO in World Model)")]
    if rand is not None:
        rows.append({"Method": "Random policy", "Seeds": "-", "Real interactions": 0, "Final score (mean)": f"{rand:.2f}"})
    df = pd.DataFrame(rows).fillna("-")
    df.to_csv(os.path.join(RESULT_DIR, f"{a.game}_comparison_table.csv"), index=False)
    md = df.to_markdown(index=False) if hasattr(df, "to_markdown") and _has_tabulate() else df.to_string(index=False)
    open(os.path.join(RESULT_DIR, f"{a.game}_comparison_table.md"), "w").write(md + "\n")
    print(md)

    # world model quality over the iterations
    if "wm_mse" in sm[0]:
        plt.figure(figsize=(6, 3.5))
        for i, d in enumerate(sm):
            plt.plot(d["real_steps"], d["wm_mse"], "o-", label="World Model" if i == 0 else None, color="tab:orange")
            plt.plot(d["real_steps"], d["wm_mse_copy"], "s--", label="Copy-last-frame guess" if i == 0 else None, color="gray")
        plt.xlabel("Real steps in dataset"); plt.ylabel("One-step pixel MSE (held-out games)")
        plt.title("World model prediction error"); plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
        plt.savefig(os.path.join(RESULT_DIR, f"{a.game}_wm_error_over_iterations.png"), dpi=140)
    print("\nSaved graphs/tables in", RESULT_DIR)


def _has_tabulate():
    try:
        import tabulate; return True
    except ImportError:
        return False

if __name__ == "__main__":
    main()
