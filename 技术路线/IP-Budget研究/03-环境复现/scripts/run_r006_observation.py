#!/usr/bin/env python3
"""Run deterministic smoke episodes with optional read-only token logging."""

import argparse
import json
import os
from pathlib import Path
import random
import sys
import time
from types import MethodType

import numpy as np
import torch
from tqdm import trange

REPO_PATH = Path("/root/gpufree-data/uninavid-workspace/repos/NaVid-VLN-CE")
sys.path.insert(0, str(REPO_PATH))

from habitat import Env
from habitat.datasets import make_dataset
from VLN_CE.vlnce_baselines.config.default import get_config


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def install_token_observer(agent, output_path, runtime_state):
    """Observe cache shapes after generation without changing model inputs/outputs."""
    original_predict = agent.predict_inference
    output_handle = open(output_path, "w", encoding="utf-8", buffering=1)

    def observed_predict(self, prompt):
        started = time.perf_counter()
        output = original_predict(prompt)
        elapsed_ms = (time.perf_counter() - started) * 1000.0

        model = self.model.get_model()
        history_frames, tokens_per_frame, _ = model.feat_cache.shape
        short_frames = min(int(history_frames), 64)
        short_tokens = short_frames * int(tokens_per_frame)
        long_tokens = (
            0 if model.long_feat_cache is None else int(model.long_feat_cache.shape[0])
        )
        current_tokens = 64
        row = {
            "run_id": runtime_state["run_id"],
            "episode_id": runtime_state["episode_id"],
            "env_step": runtime_state["env_step"],
            "inference_index": runtime_state["inference_index"],
            "model_invoked": True,
            "new_frames": int(model.new_frames),
            "history_frames_seen": int(history_frames),
            "current_tokens": current_tokens,
            "short_frames": short_frames,
            "short_tokens": short_tokens,
            "long_tokens": long_tokens,
            "history_tokens": short_tokens + long_tokens,
            "total_visual_tokens": current_tokens + short_tokens + long_tokens,
            "inference_latency_ms": elapsed_ms,
        }
        output_handle.write(json.dumps(row, ensure_ascii=True) + "\n")
        runtime_state["inference_index"] += 1
        return output

    agent.predict_inference = MethodType(observed_predict, agent)
    return output_handle


def evaluate(config, dataset, model_path, result_path, exp_save, token_log, run_id):
    from agent_uninavid import UniNaVid_Agent

    env = Env(config.TASK_CONFIG, dataset)
    agent = UniNaVid_Agent(model_path, result_path, exp_save)
    runtime_state = {
        "run_id": run_id,
        "episode_id": None,
        "env_step": 0,
        "inference_index": 0,
    }
    token_handle = None
    if token_log:
        token_handle = install_token_observer(agent, token_log, runtime_state)

    target_keys = {
        "distance_to_goal",
        "success",
        "spl",
        "path_length",
        "oracle_success",
    }

    try:
        for _ in trange(len(env.episodes), desc=run_id):
            obs = env.reset()
            episode_id = str(env.current_episode.episode_id)
            episode_seed = 6000 + int(episode_id)
            seed_everything(episode_seed)
            env.seed(episode_seed)
            agent.reset()
            runtime_state.update(
                episode_id=str(env.current_episode.episode_id),
                env_step=0,
                inference_index=0,
            )
            iter_step = 0
            continuous_rotation_count = 0
            last_dtg = 999

            while not env.episode_over:
                info = env.get_metrics()
                if info["distance_to_goal"] != last_dtg:
                    last_dtg = info["distance_to_goal"]
                    continuous_rotation_count = 0
                else:
                    continuous_rotation_count += 1

                runtime_state["env_step"] = iter_step
                action = agent.act(obs, info, env.current_episode.episode_id)
                if (
                    continuous_rotation_count > config.EVAL.EARLY_STOP_ROTATION
                    or iter_step > config.EVAL.EARLY_STOP_STEPS
                ):
                    action = {"action": 0}
                iter_step += 1
                obs = env.step(action)

            info = env.get_metrics()
            result = {key: info[key] for key in target_keys if key in info}
            result.update(
                id=str(env.current_episode.episode_id),
                executed_steps=iter_step,
                seed=episode_seed,
            )
            log_dir = os.path.join(result_path, "log")
            os.makedirs(log_dir, exist_ok=True)
            stats_path = os.path.join(log_dir, f"stats_{result['id']}.json")
            with open(stats_path, "w", encoding="utf-8") as handle:
                json.dump(result, handle, indent=4)
    finally:
        if token_handle is not None:
            token_handle.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-config", required=True)
    parser.add_argument("--episode-ids", nargs="+", required=True)
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--result-path", required=True)
    parser.add_argument("--exp-save", default="data")
    parser.add_argument("--token-log")
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()

    seed_everything(6000)
    config = get_config(args.exp_config)
    dataset = make_dataset(
        id_dataset=config.TASK_CONFIG.DATASET.TYPE,
        config=config.TASK_CONFIG.DATASET,
    )
    episode_by_id = {str(ep.episode_id): ep for ep in dataset.episodes}
    missing = [ep_id for ep_id in args.episode_ids if ep_id not in episode_by_id]
    if missing:
        raise RuntimeError(f"Missing requested episode IDs: {missing}")
    dataset.episodes = [episode_by_id[ep_id] for ep_id in args.episode_ids]
    print("R006_EPISODES=" + ",".join(args.episode_ids))
    print("R006_MODE=" + ("tokenlog" if args.token_log else "control"))
    evaluate(
        config,
        dataset,
        args.model_path,
        args.result_path,
        args.exp_save,
        args.token_log,
        args.run_id,
    )


if __name__ == "__main__":
    main()
