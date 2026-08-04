#!/usr/bin/env python3
"""Load the fixed R004 episode and reset Habitat without loading Uni-NaVid."""

import json
import os
import sys
from pathlib import Path

REPO_PATH = Path(
    "/root/gpufree-data/uninavid-workspace/repos/NaVid-VLN-CE"
)
sys.path.insert(0, str(REPO_PATH))

from habitat import Env
from habitat.datasets import make_dataset
from VLN_CE.vlnce_baselines.config.default import get_config

CONFIG_PATH = Path(
    "/root/gpufree-data/uninavid-workspace/configs/R004/"
    "uninavid_r2r_smoke1.yaml"
)
OUTPUT_PATH = Path(
    "/root/gpufree-data/uninavid-workspace/logs/R004-prep/"
    "scene-preflight.json"
)


def main() -> None:
    config = get_config(str(CONFIG_PATH))
    config.defrost()
    config.TASK_CONFIG.SIMULATOR.HABITAT_SIM_V0.GPU_DEVICE_ID = int(
        os.environ.get("HABITAT_GPU_DEVICE_ID", "0")
    )
    config.freeze()
    dataset = make_dataset(
        id_dataset=config.TASK_CONFIG.DATASET.TYPE,
        config=config.TASK_CONFIG.DATASET,
    )
    matching_episodes = [
        episode for episode in dataset.episodes if str(episode.episode_id) == "1"
    ]
    if len(matching_episodes) != 1:
        raise RuntimeError(
            f"Expected exactly one episode with ID 1, got {len(matching_episodes)}"
        )
    dataset.episodes = matching_episodes

    env = Env(config.TASK_CONFIG, dataset)
    observations = env.reset()
    episode = env.current_episode
    rgb = observations["rgb"]
    result = {
        "episode_id": str(episode.episode_id),
        "scene_id": episode.scene_id,
        "instruction": observations["instruction"]["text"],
        "rgb_shape": list(rgb.shape),
        "initial_metrics": env.get_metrics(),
    }
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(
        result,
        indent=2,
        default=lambda value: value.tolist()
        if hasattr(value, "tolist")
        else str(value),
    )
    OUTPUT_PATH.write_text(serialized, encoding="utf-8")
    print(serialized)
    env.close()


if __name__ == "__main__":
    main()
