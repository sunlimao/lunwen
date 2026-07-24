#!/usr/bin/env python3
"""从 nomad_rolling_test_v1 测试图推理 8 条路径，结果写入 runs/rolling_path_results/"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import yaml
from PIL import Image as PILImage
from torchvision import transforms

ROOT = Path("/root/nomad_test")
VN = ROOT / "visualnav-transformer-main"
sys.path.insert(0, str(VN / "train"))
sys.path.insert(0, str(ROOT / "diffusion_policy-main"))

from diffusers.schedulers.scheduling_ddpm import DDPMScheduler
from diffusion_policy.model.diffusion.conditional_unet1d import ConditionalUnet1D
from vint_train.models.nomad.nomad import NoMaD, DenseNetwork
from vint_train.models.nomad.nomad_vint import NoMaD_ViNT, replace_bn_with_gn
from vint_train.training.train_utils import get_action

OUT = ROOT / "runs" / "rolling_path_results"
OUT.mkdir(parents=True, exist_ok=True)


def load_nomad(ckpt, config, device):
    ve = NoMaD_ViNT(
        obs_encoding_size=config["encoding_size"],
        context_size=config["context_size"],
        mha_num_attention_heads=config["mha_num_attention_heads"],
        mha_num_attention_layers=config["mha_num_attention_layers"],
        mha_ff_dim_factor=config["mha_ff_dim_factor"],
    )
    ve = replace_bn_with_gn(ve)
    noise = ConditionalUnet1D(
        input_dim=2,
        global_cond_dim=config["encoding_size"],
        down_dims=config["down_dims"],
        cond_predict_scale=config["cond_predict_scale"],
    )
    dist = DenseNetwork(embedding_dim=config["encoding_size"])
    model = NoMaD(vision_encoder=ve, noise_pred_net=noise, dist_pred_net=dist)
    state = torch.load(str(ckpt), map_location=device, weights_only=False)
    model.load_state_dict(state, strict=False)
    model.to(device).eval()
    return model


def transform_images(pil_imgs, image_size):
    tfm = transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    ts = [tfm(img.convert("RGB").resize(tuple(image_size))) for img in pil_imgs]
    return torch.cat(ts, dim=0).unsqueeze(0)


@torch.inference_mode()
def infer(model, config, device, context_pils, goal_pil=None, num_samples=8):
    cs = config["context_size"]
    imgs = list(context_pils)
    while len(imgs) < cs + 1:
        imgs.insert(0, imgs[0])
    imgs = imgs[-(cs + 1) :]
    obs = transform_images(imgs, config["image_size"]).to(device)
    w, h = config["image_size"]
    if goal_pil is not None:
        goal = transform_images([goal_pil], config["image_size"]).to(device)[:, :3]
        mask = torch.zeros(1, device=device, dtype=torch.long)
        mode = "goal_conditioned"
    else:
        goal = torch.zeros((1, 3, h, w), device=device)
        mask = torch.ones(1, device=device, dtype=torch.long)
        mode = "undirected"

    t0 = time.perf_counter()
    cond = model("vision_encoder", obs_img=obs, goal_img=goal, input_goal_mask=mask)
    if len(cond.shape) == 2:
        cond = cond.repeat(num_samples, 1)
    else:
        cond = cond.repeat(num_samples, 1, 1)

    naction = torch.randn((num_samples, config["len_traj_pred"], 2), device=device)
    sch = DDPMScheduler(
        num_train_timesteps=config["num_diffusion_iters"],
        beta_schedule="squaredcos_cap_v2",
        clip_sample=True,
        prediction_type="epsilon",
    )
    sch.set_timesteps(config["num_diffusion_iters"])
    for k in sch.timesteps:
        noise_pred = model(
            "noise_pred_net", sample=naction, timestep=k, global_cond=cond
        )
        naction = sch.step(
            model_output=noise_pred, timestep=k, sample=naction
        ).prev_sample
    actions = get_action(naction).detach().cpu().numpy()
    dt = time.perf_counter() - t0
    return actions, dt, mode


def draw(frame, actions, meters_to_px=80.0):
    vis = frame.copy()
    h, w = vis.shape[:2]
    origin = (w // 2, int(h * 0.85))
    colors = [
        (0, 200, 0),
        (0, 165, 255),
        (255, 128, 0),
        (255, 0, 255),
        (255, 255, 0),
        (128, 255, 128),
        (255, 128, 128),
        (128, 128, 255),
    ]
    for i, traj in enumerate(actions):
        color = colors[i % len(colors)]
        th = 3 if i == 0 else 1
        pts = [origin]
        for x, y in traj:
            pts.append(
                (int(origin[0] - y * meters_to_px), int(origin[1] - x * meters_to_px))
            )
        for a, b in zip(pts[:-1], pts[1:]):
            cv2.line(vis, a, b, color, th, cv2.LINE_AA)
            cv2.circle(vis, b, 3, color, -1)
    return vis


def main():
    ckpt = VN / "deployment/model_weights/nomad.pth"
    with open(VN / "train/config/nomad.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("device", device)
    model = load_nomad(ckpt, config, device)

    ctx_dir = ROOT / "nomad_rolling_test_v1/full_context"
    paths = sorted(ctx_dir.glob("*.png"), key=lambda p: int(p.stem))
    paths = [p for p in paths if int(p.stem) <= 169]
    idx = 80
    cs = config["context_size"]
    window = paths[max(0, idx - cs) : idx + 1]
    context = [PILImage.open(p).convert("RGB") for p in window]
    goal = PILImage.open(ROOT / "nomad_rolling_test_v1/goal.png").convert("RGB")
    print("context_files", [p.name for p in window])

    results = {
        "source": "nomad_rolling_test_v1/full_context",
        "goal": "nomad_rolling_test_v1/goal.png",
        "context_files": [p.name for p in window],
        "num_samples": 8,
        "len_traj_pred": 8,
        "runs": [],
    }

    for name, g in [("goal_conditioned", goal), ("undirected", None)]:
        actions, dt, mode = infer(model, config, device, context, g, num_samples=8)
        np.save(OUT / f"actions_{name}.npy", actions)
        paths_list = []
        for i, traj in enumerate(actions):
            pts = [{"x": float(x), "y": float(y)} for x, y in traj]
            paths_list.append({"path_id": i, "waypoints": pts})
        results["runs"].append(
            {
                "mode": mode,
                "inference_ms": round(dt * 1000, 2),
                "hz": round(1.0 / dt, 2),
                "actions_shape": list(actions.shape),
                "paths": paths_list,
            }
        )
        frame = cv2.cvtColor(np.array(context[-1]), cv2.COLOR_RGB2BGR)
        vis = draw(frame, actions)
        cv2.putText(
            vis,
            f"NoMaD {mode} 8 paths  {dt*1000:.0f}ms",
            (10, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2,
        )
        cv2.imwrite(str(OUT / f"preview_{name}.jpg"), vis)
        print(name, "ms", round(dt * 1000, 1), "shape", actions.shape)

    with open(OUT / "path_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    lines = [
        "# NoMaD 规划路径结果（rolling_test 验证）",
        "",
        f"- 设备: `{device}`",
        f"- 上下文帧: {results['context_files']}",
        f"- 目标图: `{results['goal']}`",
        "- 输出形状: `[8条路径, 8航点, 2(x,y)]`",
        "",
    ]
    for run in results["runs"]:
        lines += [
            f"## 模式: {run['mode']}",
            "",
            f"- 推理耗时: **{run['inference_ms']} ms** ({run['hz']} Hz)",
            f"- shape: `{run['actions_shape']}`",
            "",
        ]
        for p in run["paths"]:
            pts = ", ".join([f"({w['x']:.3f},{w['y']:.3f})" for w in p["waypoints"]])
            lines.append(f"- 路径{p['path_id']}: {pts}")
        lines.append("")
    lines += [
        "## 文件",
        "",
        f"- JSON: `{OUT}/path_results.json`",
        f"- npy: `{OUT}/actions_*.npy`",
        f"- 预览图: `{OUT}/preview_*.jpg`",
        "",
    ]
    (OUT / "path_results.md").write_text("\n".join(lines), encoding="utf-8")
    print("WROTE", OUT / "path_results.md")
    print("DUMP_OK")


if __name__ == "__main__":
    main()
