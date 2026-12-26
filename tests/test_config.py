from pathlib import Path

import pytest

from kitforge.config import KitForgeConfig, load_config


def test_defaults():
    cfg = KitForgeConfig()
    assert cfg.separator == "htdemucs_ft"
    assert cfg.sample_rate == 44100
    assert cfg.models_dir.parent == cfg.cache_dir


def test_env_vars_override_defaults(monkeypatch):
    monkeypatch.setenv("KITFORGE_ROUND_ROBINS", "5")
    assert KitForgeConfig().round_robins == 5


def test_toml_then_overrides_win(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    toml = tmp_path / "kitforge.toml"
    toml.write_text("velocity_buckets = 4\nround_robins = 2\n")
    cfg = load_config(toml, round_robins=7)
    assert cfg.velocity_buckets == 4  # from the file
    assert cfg.round_robins == 7  # override beats the file


def test_missing_toml_falls_back_to_defaults(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert load_config(tmp_path / "nope.toml").velocity_buckets == 3


def test_rejects_unknown_separator():
    with pytest.raises(ValueError):
        KitForgeConfig(separator="nonsense")


def test_ensure_dirs_creates_both(tmp_path):
    cfg = KitForgeConfig(cache_dir=tmp_path / "c", models_dir=tmp_path / "c" / "models")
    cfg.ensure_dirs()
    assert Path(cfg.cache_dir).is_dir() and Path(cfg.models_dir).is_dir()
