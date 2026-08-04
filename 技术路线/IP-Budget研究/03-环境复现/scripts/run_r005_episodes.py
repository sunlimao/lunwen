#!/usr/bin/env python3
"""Run a fixed list of R2R-CE episodes with the official Uni-NaVid loop."""

import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np
from tqdm import trange

REPO_PATH = Path("/root/gpufree-data/uninavid-workspace/repos/NaVid-VLN-CE")
sys.path.insert(0, str(REPO_PATH))

from habitat import Env
from habitat.datasets import make_dataset
from VLN_CE.vlnce_baselines.config.default import get_config


def evaluate(config, dataset, model_path, result_path, exp_save):
    from agent_uninavid import UniNaVid_Agent

    env = Env(config.TASK_CONFIG, dataset)
    agent = UniNaVid_Agent(model_path, result_path, exp_save)
    early_stop_rotation = config.EVAL.EARLY_STOP_ROTATION
    early_stop_steps = config.EVAL.EARLY_STOP_STEPS
    target_keys = {
        "distance_to_goal",
        "success",
        "spl",
        "path_length",
        "oracle_success",
    }

    for _ in trange(len(env.episodes), desc="R005-fixed-smoke5"):
        obs = env.reset()
        agent.reset()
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

            action = agent.act(obs, info, env.current_episode.episode_id)
            if (
                continuous_rotation_count > early_stop_rotation
                or iter_step > early_stop_steps
            ):
                action = {"action": 0}
            iter_step += 1
            obs = env.step(action)

        info = env.get_metrics()
        result = {key: info[key] for key in target_keys if key in info}
        result["id"] = env.current_episode.episode_id
        if "data" in exp_save:
            log_dir = os.path.join(result_path, "log")
            os.makedirs(log_dir, exist_ok=True)
            stats_path = os.path.join(
                log_dir, f"stats_{env.current_episode.episode_id}.json"
            )
            with open(stats_path, "w", encoding="utf-8") as handle:
                json.dump(result, handle, indent=4)

    # Upstream writes the previous episode's GIF at the start of reset().
    # This post-loop reset only flushes the final visualization; metrics are done.
    if "video" in exp_save:
        agent.reset()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-config", required=True)
    parser.add_argument("--episode-ids", nargs="+", required=True)
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--result-path", required=True)
    parser.add_argument("--exp-save", required=True)
    args = parser.parse_args()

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
    print("R005_EPISODES=" + ",".join(args.episode_ids))
    print("R005_SCENES=" + ",".join(ep.scene_id for ep in dataset.episodes))

    np.random.seed(42)
    evaluate(config, dataset, args.model_path, args.result_path, args.exp_save)


if __name__ == "__main__":
    main()
