import pytest
import os

from doctotex.config import DoctotexConfig, load_config, VALID_MODES


# ---------------------------------------------------------------------------
# DoctotexConfig – defaults
# ---------------------------------------------------------------------------

def test_default_model():
    cfg = DoctotexConfig()
    assert cfg.model == "claude-3-5-sonnet-20241022"

def test_default_template():
    cfg = DoctotexConfig()
    assert cfg.template == "article"

def test_default_mode():
    cfg = DoctotexConfig()
    assert cfg.mode == "auto"

def test_default_context():
    cfg = DoctotexConfig()
    assert cfg.context == ""

def test_default_output_dir():
    cfg = DoctotexConfig()
    assert cfg.output_dir == "output/"


# ---------------------------------------------------------------------------
# DoctotexConfig – valid modes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("mode", sorted(VALID_MODES))
def test_valid_modes_accepted(mode):
    cfg = DoctotexConfig(mode=mode)
    assert cfg.mode == mode


def test_invalid_mode_raises():
    with pytest.raises(ValueError, match="Invalid mode"):
        DoctotexConfig(mode="batch")


# ---------------------------------------------------------------------------
# DoctotexConfig – field overrides
# ---------------------------------------------------------------------------

def test_custom_fields():
    cfg = DoctotexConfig(
        model="gpt-4o",
        template="report",
        mode="co-pilot",
        context="Convert this thesis.",
        output_dir="/tmp/out/",
    )
    assert cfg.model == "gpt-4o"
    assert cfg.template == "report"
    assert cfg.mode == "co-pilot"
    assert cfg.context == "Convert this thesis."
    assert cfg.output_dir == "/tmp/out/"


# ---------------------------------------------------------------------------
# load_config – no path / missing file
# ---------------------------------------------------------------------------

def test_load_config_no_path_returns_defaults():
    cfg = load_config()
    assert cfg == DoctotexConfig()

def test_load_config_none_returns_defaults():
    cfg = load_config(None)
    assert cfg == DoctotexConfig()

def test_load_config_missing_file_returns_defaults(tmp_path):
    cfg = load_config(str(tmp_path / "nonexistent.yaml"))
    assert cfg == DoctotexConfig()


# ---------------------------------------------------------------------------
# load_config – YAML files
# ---------------------------------------------------------------------------

def test_load_config_full_yaml(tmp_path):
    yaml_file = tmp_path / "cfg.yaml"
    yaml_file.write_text(
        "model: gpt-4o\n"
        "template: report\n"
        "mode: step-by-step\n"
        "context: My context\n"
        "output_dir: /out/\n",
        encoding="utf-8",
    )
    cfg = load_config(str(yaml_file))
    assert cfg.model == "gpt-4o"
    assert cfg.template == "report"
    assert cfg.mode == "step-by-step"
    assert cfg.context == "My context"
    assert cfg.output_dir == "/out/"


def test_load_config_partial_yaml_falls_back_to_defaults(tmp_path):
    yaml_file = tmp_path / "partial.yaml"
    yaml_file.write_text("model: claude-3-opus-20240229\n", encoding="utf-8")
    cfg = load_config(str(yaml_file))
    assert cfg.model == "claude-3-opus-20240229"
    # untouched fields stay at defaults
    assert cfg.template == "article"
    assert cfg.mode == "auto"
    assert cfg.output_dir == "output/"


def test_load_config_unknown_keys_ignored(tmp_path):
    yaml_file = tmp_path / "extra.yaml"
    yaml_file.write_text(
        "model: gpt-4o\n"
        "future_key: some_value\n"
        "another_unknown: 42\n",
        encoding="utf-8",
    )
    cfg = load_config(str(yaml_file))
    assert cfg.model == "gpt-4o"
    assert not hasattr(cfg, "future_key")


def test_load_config_empty_yaml_returns_defaults(tmp_path):
    yaml_file = tmp_path / "empty.yaml"
    yaml_file.write_text("", encoding="utf-8")
    cfg = load_config(str(yaml_file))
    assert cfg == DoctotexConfig()


def test_load_config_invalid_mode_in_yaml_raises(tmp_path):
    yaml_file = tmp_path / "bad_mode.yaml"
    yaml_file.write_text("mode: turbo\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid mode"):
        load_config(str(yaml_file))
