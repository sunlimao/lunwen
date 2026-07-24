#!/usr/bin/env python3
"""NoMaD GPU smoke test — no ROS. Only uses /root/nomad_test."""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import numpy as np
import torch
import yaml
from PIL import Image as PILImage
from torchvision import transforms

ROOT = Path("/root/nomad_test")
VN = ROOT / "visualnav-transformer-main"
sys.path.insert(0, str(VN / "train"))
sys.path.insert(0, str(ROOT / "diffusion_policy-main"))
sys.path.insert(0, str(VN / "deployment" / "src"))

from diffusers.schedulers.scheduling_ddpm import DDPMScheduler
from diffusion_policy.model.diffusion.conditional_unet1d import ConditionalUnet1D
from vint_train.models.nomad.nomad import NoMaD, DenseNetwork
from vint_train.models.nomad.nomad_vint import NoMaD_ViNT, replace_bn_with_gn
from vint_train.training.train_utils import get_action


def load_nomad(ckpt: Path, config: dict, device: torch.device) -> torch.nn.Module:
    vision_encoder = NoMaD_ViNT(
        obs_encoding_size=config["encoding_size"],
        context_size=config["context_size"],
        mha_num_attention_heads=config["mha_num_attention_heads"],
        mha_num_attention_layers=config["mha_num_attention_layers"],
        mha_ff_dim_factor=config["mha_ff_dim_factor"],
    )
    vision_encoder = replace_bn_with_gn(vision_encoder)
    noise_pred_net = ConditionalUnet1D(
        input_dim=2,
        global_cond_dim=config["encoding_size"],
        down_dims=config["down_dims"],
        cond_predict_scale=config["cond_predict_scale"],
    )
    dist_pred_network = DenseNetwork(embedding_dim=config["encoding_size"])
    model = NoMaD(
        vision_encoder=vision_encoder,
        noise_pred_net=noise_pred_net,
        dist_pred_net=dist_pred_network,
    )
    state = torch.load(ckpt, map_location=device, weights_only=False)
    model.load_state_dict(state, strict=False)
    model.to(device)
    model.eval()
    return model


def transform_images(pil_imgs, image_size):
    tfm = transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    tensors = []
    for img in pil_imgs:
        img = img.convert("RGB").resize(tuple(image_size))
        tensors.append(tfm(img))
    return torch.cat(tensors, dim=0).unsqueeze(0)


def find_context_images() -> list[PILImage.Image]:
    candidates = [
        ROOT / "nomad_live_input_v1" / "current" / "context",
        ROOT / "nomad_rolling_test_v1" / "full_context",
    ]
    paths = []
    for d in candidates:
        if d.exists():
            for ext in ("*.png", "*.jpg", "*.jpeg"):
                paths.extend(sorted(d.glob(ext)))
            if paths:
                break
    imgs = []
    for p in paths[:8]:
        try:
            imgs.append(PILImage.open(p).convert("RGB"))
        except Exception:
            pass
    return imgs


@torch.inference_mode()
def run_diffusion(model, config, device, context_imgs, num_samples=1, mask_goal=True):
    context_size = config["context_size"]
    while len(context_imgs) < context_size + 1:
        context_imgs = [context_imgs[0]] + context_imgs if context_imgs else [
            PILImage.new("RGB", tuple(config["image_size"]), (128, 128, 128))
        ] * (context_size + 1)
    context_imgs = context_imgs[-(context_size + 1) :]

    obs = transform_images(context_imgs, config["image_size"]).to(device)
    fake_goal = torch.zeros((1, 3, *config["image_size"]), device=device)
    mask = torch.ones(1, device=device, dtype=torch.long) if mask_goal else torch.zeros(
        1, device=device, dtype=torch.long
    )

    t0 = time.perf_counter()
    obs_cond = model(
        "vision_encoder",
        obs_img=obs,
        goal_img=fake_goal,
        input_goal_mask=mask,
    )
    if len(obs_cond.shape) == 2:
        obs_cond = obs_cond.repeat(num_samples, 1)
    else:
        obs_cond = obs_cond.repeat(num_samples, 1, 1)

    naction = torch.randn(
        (num_samples, config["len_traj_pred"], 2), device=device
    )
    scheduler = DDPMScheduler(
        num_train_timesteps=config["num_diffusion_iters"],
        beta_schedule="squaredcos_cap_v2",
        clip_sample=True,
        prediction_type="epsilon",
    )
    scheduler.set_timesteps(config["num_diffusion_iters"])
    for k in scheduler.timesteps:
        noise_pred = model(
            "noise_pred_net",
            sample=naction,
            timestep=k,
            global_cond=obs_cond,
        )
        naction = scheduler.step(
            model_output=noise_pred, timestep=k, sample=naction
        ).prev_sample
    actions = get_action(naction).detach().cpu().numpy()
    dt = time.perf_counter() - t0
    return actions, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--num-samples", type=int, default=1)
    args = ap.parse_args()

    ckpt = VN / "deployment" / "model_weights" / "nomad.pth"
    cfg_path = VN / "train" / "config" / "nomad.yaml"
    assert ckpt.exists(), f"missing {ckpt}"
    with open(cfg_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device={device} ckpt={ckpt} size={ckpt.stat().st_size/1e6:.1f}MB")
    print(f"context_size={config['context_size']} image_size={config['image_size']}")

    model = load_nomad(ckpt, config, device)
    print("model_loaded")

    imgs = find_context_images()
    if not imgs:
        print("no context images found, using synthetic gray frames")
        imgs = [
            PILImage.new("RGB", (640, 480), (100 + i * 20, 100, 100))
            for i in range(config["context_size"] + 1)
        ]
    else:
        print(f"using {len(imgs)} context images")

    actions, dt = run_diffusion(
        model, config, device, imgs, num_samples=args.num_samples, mask_goal=True
    )
    print(f"inference_s={dt:.3f} hz={1.0/dt:.2f}")
    print("waypoints_sample0 (len_traj x 2):")
    print(np.array2string(actions[0], precision=4, suppress_small=True))
    out = ROOT / "logs" / "smoke_waypoints.npy"
    out.parent.mkdir(parents=True, exist_ok=True)
    np.save(out, actions)
    print(f"saved {out}")
    print("SMOKE_OK")


if __name__ == "__main__":
    main()
