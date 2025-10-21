from xdg import xdg_config_dirs, xdg_config_home
from confluence_poster.poster_config import Config, PartialConfig
from collections import UserDict
from collections.abc import Mapping
from pathlib import Path


def merge_configs(first_config: Mapping, other_config: Mapping):
    """Merges two configs together, like so:
    {'auth': {'user': 'a'}} + {'auth': {'password': 'b'}} = {'auth': {'user': 'a', 'password': 'b'}}"""
    for key in set(first_config).union(other_config):
        if key in first_config and key in other_config:
            check_list = [
                isinstance(_, dict) for _ in [first_config[key], other_config[key]]
            ]
            if all(check_list):
                yield key, dict(merge_configs(first_config[key], other_config[key]))
            elif isinstance(first_config[key], type(other_config[key])):
                yield key, other_config[key]
            elif check_list.count(True) == 1:  # one and only one is a dict
                raise ValueError(
                    f"{key} is a section in one of the configs, not in another"
                )
            else:
                raise ValueError(f"{key} key is malformed in one of the configs")

        elif key in first_config:
            yield key, first_config[key]
        else:
            yield key, other_config[key]


def load_config(local_config: Path) -> Config:
    """Function that goes through the config directories trying to load the config.
    Reads configs from XDG_CONFIG_DIRS, then from XDG_CONFIG_HOME, then the local one - either the default one, or
    supplied through command line."""
    
    # Start with empty config
    merged_config = {}
    
    # Load configs from XDG_CONFIG_DIRS
    for config_dir in xdg_config_dirs():
        config_file = Path(config_dir) / "confluence-poster" / "config.toml"
        if config_file.exists():
            partial_config = PartialConfig.from_file(config_file)
            merged_config = dict(merge_configs(merged_config, partial_config))
    
    # Load config from XDG_CONFIG_HOME
    home_config_file = xdg_config_home() / "confluence-poster" / "config.toml"
    if home_config_file.exists():
        partial_config = PartialConfig.from_file(home_config_file)
        merged_config = dict(merge_configs(merged_config, partial_config))
    
    # Load local config
    if local_config.exists():
        partial_config = PartialConfig.from_file(local_config)
        merged_config = dict(merge_configs(merged_config, partial_config))
    
    # Convert to Config object
    return Config(merged_config)
