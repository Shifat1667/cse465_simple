"""
MODULE 2 - The World Model (a small neural network that "imagines" the game).

Input : the last 4 frames (4x64x64) + the action the agent takes
Output: the NEXT frame (1x64x64)  and the reward (-1, 0 or +1)

Architecture (a small "U-Net"-style convolutional encoder/decoder):

   4 frames --> [conv] --> [conv] --> [conv] --> bottleneck (128 x 8 x 8)
                                          + action embedding added here
                                          (+ optional random latent z, see below)
   bottleneck --> [deconv] --> [deconv] --> [deconv] --> "change" image
   predicted next frame = last frame + change          (the network only has to learn what MOVES)
   bottleneck --> small MLP --> reward class (-1 / 0 / +1)

Skip connections copy detail from the encoder to the decoder, which helps draw a tiny
object like the Pong ball at the right pixel.

Stochasticity (optional, `stochastic=True`) - a simplified version of the paper's idea:
  During training a "posterior" network looks at the real next frame and picks a small
  discrete code z (8 categorical variables x 8 classes). The model must use z to help
  predict the frame. A "prior" network that only sees the past learns to guess z, via a KL
  loss. While imagining, z is SAMPLED from the prior, so the model can produce different
  plausible futures instead of one blurry average.
"""
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from config import FRAME_STACK, IMG_SIZE


def _conv(i, o, k=3, s=1, p=1):
    return nn.Sequential(nn.Conv2d(i, o, k, s, p), nn.ReLU(inplace=True))


class Encoder(nn.Module):
    def __init__(self, in_ch, ch):
        super().__init__()
        self.c1 = _conv(in_ch, ch, 4, 2, 1)         # 64 -> 32
        self.c2 = _conv(ch, ch * 2, 4, 2, 1)        # 32 -> 16
        self.c3 = _conv(ch * 2, ch * 4, 4, 2, 1)    # 16 -> 8

    def forward(self, x):
        e1 = self.c1(x)
        e2 = self.c2(e1)
        e3 = self.c3(e2)
        return e1, e2, e3


class WorldModel(nn.Module):
    def __init__(self, n_actions, ch=16, stochastic=False, n_cat=8, n_cls=8):
        super().__init__()
        self.n_actions, self.stochastic = n_actions, stochastic
        self.n_cat, self.n_cls = n_cat, n_cls
        C = ch * 4
        self.flat = C * (IMG_SIZE // 8) ** 2

        self.enc = Encoder(FRAME_STACK, ch)
        self.act_emb = nn.Embedding(n_actions, C)
        self.mid1, self.mid2 = _conv(C, C), _conv(C, C)

        if stochastic:
            self.prior = nn.Linear(self.flat, n_cat * n_cls)
            self.post_enc = Encoder(FRAME_STACK + 1, ch)          # sees stack + REAL next frame
            self.post = nn.Linear(self.flat * 2, n_cat * n_cls)
            self.z_proj = nn.Linear(n_cat * n_cls, C)

        self.up3 = nn.ConvTranspose2d(C, ch * 2, 4, 2, 1)         # 8 -> 16
        self.d3 = _conv(ch * 4, ch * 2)
        self.up2 = nn.ConvTranspose2d(ch * 2, ch, 4, 2, 1)        # 16 -> 32
        self.d2 = _conv(ch * 2, ch)
        self.up1 = nn.ConvTranspose2d(ch, ch, 4, 2, 1)            # 32 -> 64
        self.out = nn.Sequential(_conv(ch + FRAME_STACK, ch), nn.Conv2d(ch, 1, 3, 1, 1))

        self.reward_head = nn.Sequential(nn.Linear(self.flat, 128), nn.ReLU(inplace=True), nn.Linear(128, 3))

    # --- sample a discrete latent (straight-through one-hot) ---
    def _sample_z(self, logits):
        logits = logits.view(-1, self.n_cat, self.n_cls)
        probs = logits.softmax(-1)
        idx = torch.distributions.Categorical(probs=probs).sample()
        onehot = F.one_hot(idx, self.n_cls).float()
        z = onehot + probs - probs.detach()                       # gradients flow via probs
        return z.view(z.shape[0], -1)

    def forward(self, stack, action, next_frame=None):
        """
        stack: (B,4,H,W) floats in [0,1]; action: (B,) long; next_frame: (B,1,H,W) or None.
        Returns dict(pred=(B,1,H,W), reward_logits=(B,3), kl=scalar tensor).
        """
        e1, e2, e3 = self.enc(stack)
        h = e3 + self.act_emb(action)[:, :, None, None]
        h = h + self.mid2(self.mid1(h))
        kl = stack.new_zeros(())
        if self.stochastic:
            flat = h.flatten(1)
            prior_logits = self.prior(flat)
            if next_frame is not None:                            # training: z from the real future
                _, _, p3 = self.post_enc(torch.cat([stack, next_frame], 1))
                post_logits = self.post(torch.cat([flat, p3.flatten(1)], 1))
                z = self._sample_z(post_logits)
                q = post_logits.view(-1, self.n_cat, self.n_cls).log_softmax(-1)
                p = prior_logits.view(-1, self.n_cat, self.n_cls).log_softmax(-1)
                kl = (q.exp() * (q - p)).sum(-1).mean()           # KL(q || p), averaged
            else:                                                 # imagining: z from the prior
                z = self._sample_z(prior_logits)
            h = h + self.z_proj(z)[:, :, None, None]
        d = self.d3(torch.cat([self.up3(h), e2], 1))
        d = self.d2(torch.cat([self.up2(d), e1], 1))
        d = self.up1(d)
        delta = torch.tanh(self.out(torch.cat([d, stack], 1)))
        pred = stack[:, -1:] + delta
        return dict(pred=pred, reward_logits=self.reward_head(h.flatten(1)), kl=kl)

    @torch.no_grad()
    def imagine(self, stack_uint8, action):
        """Used by the learned environment: one imagined step. Returns uint8 frame + reward in {-1,0,1}."""
        out = self.forward(stack_uint8.float() / 255.0, action)
        pred = torch.nan_to_num(out["pred"], nan=0.0, posinf=1.0, neginf=0.0).clamp(0, 1)
        frame = (pred * 255).round().to(torch.uint8)
        reward = out["reward_logits"].argmax(-1) - 1
        return frame, reward, out["reward_logits"].softmax(-1)


# ------------------------------------------------------------------ training
def reward_class_weights(buf):
    """Rewards are rare (mostly 0). Give the rare classes more weight, gently (square root)."""
    counts = buf.reward_counts().astype(np.float64) + 1.0
    w = (counts.sum() / (3 * counts)) ** 0.5
    return torch.tensor(w / w.min(), dtype=torch.float32)


def frame_loss(pred, target, last, change_weight=10.0):
    """
    Pixel loss. Most pixels never change, so we give 10x weight to pixels that DO change
    (ball, paddles). Otherwise the network could ignore them and still look 'accurate'.
    """
    changed = ((target - last).abs() > 0.02).float()
    w = 1.0 + (change_weight - 1.0) * changed
    return (w * (pred - target) ** 2).mean() * 100.0


def train_world_model(model, train_buf, val_buf, steps, batch_size, device, lr=3e-4, kl_weight=0.05,
                      unroll=3, reward_frac=0.3, log_every=200, verbose=True):
    """
    Training with "unrolling": for each example the model first predicts frame t+1 from REAL
    frames, then predicts t+2 using its OWN previous prediction as part of the input, and so on
    for `unroll` steps. This teaches the model to cope with its own small mistakes, so errors
    do not explode when it imagines for many steps in a row.
    """
    model.train()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    hist, t0 = [], time.time()
    for step in range(1, steps + 1):
        stack, acts, nxts, rews = train_buf.sample_sequence_batch(batch_size, unroll, device,
                                                                  reward_frac=reward_frac)
        loss, lf, lr_, lk = 0.0, 0.0, 0.0, 0.0
        for j in range(unroll):
            nxt = nxts[:, j:j + 1]
            out = model(stack, acts[:, j], nxt)
            l_frame = frame_loss(out["pred"], nxt, stack[:, -1:])
            l_rew = F.cross_entropy(out["reward_logits"], rews[:, j])
            loss = loss + (l_frame + l_rew + kl_weight * out["kl"]) / unroll
            if j == 0:
                lf, lr_, lk = l_frame.item(), l_rew.item(), float(out["kl"])
            stack = torch.cat([stack[:, 1:], out["pred"].detach().clamp(0, 1)], 1)
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 10.0)
        opt.step()
        if step % log_every == 0 or step == steps:
            hist.append(dict(step=step, loss=loss.item(), frame=lf, reward=lr_, kl=lk, seconds=time.time() - t0))
            if verbose:
                print(f"  wm step {step:5d}/{steps}  loss {loss.item():.4f}  frame {lf:.4f}  "
                      f"reward {lr_:.4f}  kl {lk:.3f}  ({time.time()-t0:.0f}s)", flush=True)
    return hist


@torch.no_grad()
def one_step_metrics(model, buf, device, n=2000, batch=250):
    """Prediction quality when the model is always given REAL past frames."""
    model.eval()
    mse = mse_copy = mse_chg = mse_chg_copy = 0.0
    n_chg = 0
    rew_ok = 0
    tp = fp = fn = 0
    tot = 0
    for _ in range(max(1, n // batch)):
        stack, act, nxt, rew = buf.sample_batch(batch, device)
        out = model(stack, act)                       # no next frame given: sample from prior if stochastic
        pred = out["pred"].clamp(0, 1)
        last = stack[:, -1:]
        mse += ((pred - nxt) ** 2).mean().item() * batch
        mse_copy += ((last - nxt) ** 2).mean().item() * batch
        chg = ((nxt - last).abs() > 0.02)
        if chg.any():
            mse_chg += ((pred - nxt)[chg] ** 2).sum().item()
            mse_chg_copy += ((last - nxt)[chg] ** 2).sum().item()
            n_chg += chg.sum().item()
        pc = out["reward_logits"].argmax(-1)
        rew_ok += (pc == rew).sum().item()
        nz_true, nz_pred = rew != 1, pc != 1
        tp += (nz_true & nz_pred & (pc == rew)).sum().item()
        fp += (nz_pred & ~(nz_true & (pc == rew))).sum().item()
        fn += (nz_true & ~(nz_pred & (pc == rew))).sum().item()
        tot += batch
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    return dict(mse=mse / tot, mse_copy_last_frame=mse_copy / tot,
                mse_changed_pixels=mse_chg / max(1, n_chg),
                mse_changed_pixels_copy_last=mse_chg_copy / max(1, n_chg),
                reward_accuracy=rew_ok / tot, reward_precision=prec, reward_recall=rec,
                psnr_db=float(-10 * np.log10(max(mse / tot, 1e-10))))


@torch.no_grad()
def open_loop_rollout(model, start_stack_u8, actions, device):
    """
    Let the model imagine `h` steps in a row using ONLY its own predictions (no real frames),
    but with the real actions. Errors pile up over time - this measures how fast.
    start_stack_u8: (n,4,H,W) uint8; actions: (n,h). Returns frames (n,h,H,W) uint8, rewards (n,h).
    """
    model.eval()
    stack = start_stack_u8.to(device)
    frames, rewards = [], []
    for t in range(actions.shape[1]):
        f, r, _ = model.imagine(stack, actions[:, t].to(device))
        stack = torch.cat([stack[:, 1:], f], 1)
        frames.append(f[:, 0])
        rewards.append(r)
    return torch.stack(frames, 1), torch.stack(rewards, 1)
