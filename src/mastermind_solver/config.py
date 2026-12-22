from pathlib import Path
import sys
import os
import tomlkit as tlk

dir_path = Path.home() / '.mastermind'
history_path = dir_path / 'history'
config_path =dir_path / 'config.toml'


def find_path(path) :
    try :
        filepath = os.path.join(sys._MEIPASS, path)
    except AttributeError:
        filepath = os.path.join(os.path.dirname(__file__), path)
    return filepath

def check_config() :
    with open(find_path("Configurations/config.toml"), mode = 'rt', encoding = 'utf-8') as f :
        default_config = tlk.load(f)

    if not dir_path.exists() :
        dir_path.mkdir()
        with open(config_path, mode = 'w', encoding ="utf-8") as f :
            tlk.dump(default_config, f)
        history_path.mkdir()
    if config_path.exists():
        with open(config_path, encoding="utf-8") as f:
            config = tlk.load(f)
        merge_defaults(config, default_config)
    else:
        config = default_config
    with open(config_path, "w", encoding="utf-8") as f:
        tlk.dump(config, f)
    if not history_path.exists() :
        history_path.mkdir()

def merge_defaults(config, default):
    for key, value in default.items():
        if key not in config:
            config[key] = value
        elif isinstance(value, dict):
            merge_defaults(config[key], value)