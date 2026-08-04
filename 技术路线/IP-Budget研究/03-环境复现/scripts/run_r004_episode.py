#!/usr/bin/env python3
"""Run exactly one fixed R2R-CE episode through the official evaluator."""

import argparse
from pathlib import Path
import sys

REPO_PATH = Path(
    "/root/gpufree-data/uninavid-workspace/repos/NaVid-VLN-CE"
)
sys.path.insert(0, str(REPO_PATH))

from habitat.datasets import make_dataset
from VLN_CE.vlnce_baselines.config.default import get_config
from run import evaluate_agent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-config", required=True)
    parser.add_argument("--episode-id", required=True)
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--result-path", required=True)
    parser.add_argument("--model-name", required=True)
    parser.add_argument("--exp-save", required=True)
    args = parser.parse_args()

    config = get_config(args.exp_config)
    dataset = make_dataset(
        id_dataset=config.TASK_CONFIG.DATASET.TYPE,
        config=config.TASK_CONFIG.DATASET,
    )
    matching_episodes = [
        episode
        for episode in dataset.episodes
        if str(episode.episode_id) == args.episode_id
    ]
    if len(matching_episodes) != 1:
        raise RuntimeError(
            f"Expected exactly one episode with ID {args.episode_id}, "
            f"got {len(matching_episodes)}"
        )
    dataset.episodes = matching_episodes
    episode = matching_episodes[0]
    print(f"R004_EPISODE_ID={episode.episode_id}")
    print(f"R004_SCENE_ID={episode.scene_id}")

    evaluate_agent(
        config,
        split_id=0,
        dataset=dataset,
        model_path=args.model_path,
        result_path=args.result_path,
        model_name=args.model_name,
        exp_save=args.exp_save,
    )


if __name__ == "__main__":
    main()
