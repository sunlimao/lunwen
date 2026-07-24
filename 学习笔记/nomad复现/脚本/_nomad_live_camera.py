#!/usr/bin/env python3
"""
NoMaD 实时摄像头 / 视频推理
- 输入: USB 摄像头 / 视频文件 / RTSP
- 输出: 8 条候选路径叠加可视化，可选保存 mp4 / 预览图

用法示例:
  source /root/nomad_test/.venv/bin/activate
  python /root/nomad_test/nomad_live_camera.py --source 0 --num-samples 8
  python /root/nomad_test/nomad_live_camera.py --source /path/video.mp4 --num-samples 8
  python /root/nomad_test/nomad_live_camera.py --source rtsp://... --num-samples 8 --headless
"""
from __future__ import annotations

import argparse
import sys
import time
from collections import deque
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
    state = torch.load(str(ckpt), map_location=device, weights_only=False)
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


@torch.inference_mode()
def predict_paths(model, config, device, context_pils, num_samples=8, mask_goal=True, goal_pil=None):
    context_size = config["context_size"]
    imgs = list(context_pils)
    while len(imgs) < context_size + 1:
        imgs.insert(0, imgs[0])
    imgs = imgs[-(context_size + 1) :]

    obs = transform_images(imgs, config["image_size"]).to(device)
    w, h = config["image_size"][0], config["image_size"][1]
    if goal_pil is not None and not mask_goal:
        goal = transform_images([goal_pil], config["image_size"]).to(device)[:, :3]
        mask = torch.zeros(1, device=device, dtype=torch.long)
    else:
        goal = torch.zeros((1, 3, h, w), device=device)
        mask = torch.ones(1, device=device, dtype=torch.long)

    t0 = time.perf_counter()
    obs_cond = model(
        "vision_encoder",
        obs_img=obs,
        goal_img=goal,
        input_goal_mask=mask,
    )
    if len(obs_cond.shape) == 2:
        obs_cond = obs_cond.repeat(num_samples, 1)
    else:
        obs_cond = obs_cond.repeat(num_samples, 1, 1)

    naction = torch.randn((num_samples, config["len_traj_pred"], 2), device=device)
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
        naction = scheduler.step(model_output=noise_pred, timestep=k, sample=naction).prev_sample

    actions = get_action(naction).detach().cpu().numpy()  # [N, T, 2]
    dt = time.perf_counter() - t0
    return actions, dt


def draw_paths(frame_bgr, actions, meters_to_px=80.0, chosen_idx=0):
    """把相对航点画到图像下方中心为原点的俯视投影。"""
    vis = frame_bgr.copy()
    h, w = vis.shape[:2]
    origin = (w // 2, int(h * 0.85))
    cv2.circle(vis, origin, 4, (0, 255, 255), -1)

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
        thickness = 3 if i == chosen_idx else 1
        pts = [origin]
        # traj: x forward, y left/right (GNM/NoMaD convention)
        for x, y in traj:
            px = int(origin[0] - y * meters_to_px)
            py = int(origin[1] - x * meters_to_px)
            pts.append((px, py))
        for a, b in zip(pts[:-1], pts[1:]):
            cv2.line(vis, a, b, color, thickness, cv2.LINE_AA)
            cv2.circle(vis, b, 3, color, -1)

    return vis


def open_source(source: str):
    # numeric camera index
    if source.isdigit():
        cap = cv2.VideoCapture(int(source))
    else:
        cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise RuntimeError(f"无法打开视频源: {source}")
    return cap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="0", help="摄像头索引 / 视频路径 / RTSP URL")
    ap.add_argument("--num-samples", type=int, default=8, help="候选路径条数")
    ap.add_argument("--infer-every", type=int, default=1, help="每隔 N 帧推理一次")
    ap.add_argument("--max-frames", type=int, default=0, help=">0 时跑满即停（方便无界面测试）")
    ap.add_argument("--headless", action="store_true", help="无窗口，只写文件")
    ap.add_argument("--save-dir", default=str(ROOT / "runs" / "live_camera"))
    ap.add_argument("--goal", default="", help="可选目标图路径；提供则 goal-conditioned")
    ap.add_argument("--waypoint-idx", type=int, default=2, help="选中路径用于控制的航点下标")
    args = ap.parse_args()

    ckpt = VN / "deployment" / "model_weights" / "nomad.pth"
    cfg_path = VN / "train" / "config" / "nomad.yaml"
    if not ckpt.exists():
        raise FileNotFoundError(ckpt)
    with open(cfg_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[init] device={device} samples={args.num_samples} source={args.source}")
    model = load_nomad(ckpt, config, device)
    print("[init] model loaded")

    goal_pil = None
    mask_goal = True
    if args.goal:
        goal_pil = PILImage.open(args.goal).convert("RGB")
        mask_goal = False
        print(f"[init] goal-conditioned: {args.goal}")

    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    preview_path = save_dir / "preview.jpg"
    video_path = save_dir / "live_out.mp4"

    cap = open_source(args.source)
    context_size = config["context_size"]
    buf: deque[PILImage.Image] = deque(maxlen=context_size + 1)

    writer = None
    last_actions = None
    frame_i = 0
    infer_count = 0
    t_start = time.time()

    print("[run] q=退出（有窗口时）; Ctrl+C 也可")
    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                print("[run] 读帧结束/失败")
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            buf.append(PILImage.fromarray(rgb))

            need_infer = (
                len(buf) >= context_size + 1
                and (frame_i % max(1, args.infer_every) == 0)
            )
            dt = None
            if need_infer:
                last_actions, dt = predict_paths(
                    model,
                    config,
                    device,
                    list(buf),
                    num_samples=args.num_samples,
                    mask_goal=mask_goal,
                    goal_pil=goal_pil,
                )
                infer_count += 1

            vis = frame
            if last_actions is not None:
                vis = draw_paths(frame, last_actions, chosen_idx=0)
                hz = (1.0 / dt) if dt else 0.0
                cv2.putText(
                    vis,
                    f"NoMaD x{args.num_samples}  infer={dt*1000:.0f}ms ({hz:.1f}Hz)  frame={frame_i}",
                    (12, 28),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA,
                )
                # 打印选中路径的控制航点
                wp = last_actions[0, args.waypoint_idx]
                cv2.putText(
                    vis,
                    f"chosen[0] wp{args.waypoint_idx}=({wp[0]:.2f},{wp[1]:.2f})",
                    (12, 56),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA,
                )

            if writer is None:
                h, w = vis.shape[:2]
                writer = cv2.VideoWriter(
                    str(video_path),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    10.0,
                    (w, h),
                )
            writer.write(vis)
            cv2.imwrite(str(preview_path), vis)

            if not args.headless:
                cv2.imshow("NoMaD Live", vis)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            frame_i += 1
            if args.max_frames > 0 and frame_i >= args.max_frames:
                break

            if frame_i % 30 == 0:
                elapsed = time.time() - t_start
                print(
                    f"[stat] frames={frame_i} infers={infer_count} "
                    f"avg_fps={frame_i/max(elapsed,1e-6):.2f} last_infer_ms={(dt or 0)*1000:.1f}"
                )
    except KeyboardInterrupt:
        print("[run] interrupted")
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if not args.headless:
            cv2.destroyAllWindows()

    print(f"[done] preview={preview_path}")
    print(f"[done] video={video_path}")
    if last_actions is not None:
        np.save(save_dir / "last_actions.npy", last_actions)
        print(f"[done] actions shape={last_actions.shape}  # [num_samples, 8, 2]")
    print("LIVE_OK")


if __name__ == "__main__":
    main()
