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
        with open(config_path, mode = 'w', encoding ="utf-8") as file :
            tlk.dump(default_config, file)
        history_path.mkdir()
    elif not config_path.exists() :
        with open(config_path, mode = 'w', encoding='utf-8') as file :
            tlk.dump(default_config, file)
    elif not history_path.exists() :
        history_path.mkdir()