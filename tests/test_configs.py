import tomllib

import pytest

from conftest import ROOT


def load(name):
    with open(ROOT / "configs" / name, "rb") as fh:
        return tomllib.load(fh)


def test_train_config_is_consistent():
    p = load("char_template.toml")["parameters"]
    assert p["network_alpha"] <= p["network_dim"]
    assert p["max_train_steps"] % p["save_every_n_steps"] == 0


def test_dataset_tiers_and_repeats():
    subsets = load("dataset_template.toml")["datasets"][0]["subsets"]
    assert [s["num_repeats"] for s in subsets] == [5, 3, 2, 1]


def test_dataset_paths_match_readme():
    subsets = load("dataset_template.toml")["datasets"][0]["subsets"]
    assert all(s["image_dir"].startswith("dataset_template/") for s in subsets)
