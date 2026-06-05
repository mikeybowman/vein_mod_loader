import json
import os
import datetime
from typing import Dict, Any


class ConfigManager:
    def __init__(self, custom_path=None):
        appdata = os.path.expandvars("%APPDATA%")
        self.config_dir = custom_path or os.path.join(appdata, 'VeinModLoader')
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_file = os.path.join(self.config_dir, 'config.json')
        self.config = self.load_config()

    def _defaults(self) -> Dict[str, Any]:
        return {
            "game_path": "",
            "mod_folder_path": "",
            "game_data_path": "",
            "launch_options": "",
            "current_profile": "Default",
            "config_location": self.config_dir,
            "github_url": "https://github.com/mikeybowman/vein_mod_loader",
            "profiles": {
                "Default": {
                    "game_path": "",
                    "mod_folder_path": "",
                    "game_data_path": "",
                    "launch_options": "",
                    "enabled_mods": []
                }
            }
        }

    def load_config(self) -> Dict[str, Any]:
        base = self._defaults()
        if not os.path.exists(self.config_file):
            return base
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                saved = json.load(f)
            base.update(saved)
            # Make sure Default profile always exists
            if "Default" not in base["profiles"]:
                base["profiles"]["Default"] = self._defaults()["profiles"]["Default"]
            return base
        except Exception as e:
            print(f"Config load error: {e}")
            return base

    def save_config(self, config: Dict[str, Any]):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Config save error: {e}")

    def change_config_location(self, new_path) -> bool:
        try:
            os.makedirs(new_path, exist_ok=True)
            new_file = os.path.join(new_path, 'config.json')
            with open(new_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            try:
                os.remove(self.config_file)
            except Exception:
                pass
            self.config_dir = new_path
            self.config_file = new_file
            self.config["config_location"] = new_path
            return True
        except Exception as e:
            print(f"Config relocate error: {e}")
            return False


class ProfileManager:
    def __init__(self, profiles: Dict[str, Any]):
        self.profiles = profiles
        self.max_profiles = 10

    def get_profile_names(self):
        return list(self.profiles.keys())

    def get_profile(self, name: str) -> Dict[str, Any]:
        return self.profiles.get(name, {})

    def create_profile(self, name: str) -> bool:
        name = name.strip()
        if not name or name in self.profiles or len(self.profiles) >= self.max_profiles:
            return False
        self.profiles[name] = {
            "game_path": "",
            "mod_folder_path": "",
            "game_data_path": "",
            "launch_options": "",
            "enabled_mods": []
        }
        return True

    def delete_profile(self, name: str) -> bool:
        if name == "Default" or name not in self.profiles:
            return False
        del self.profiles[name]
        return True

    def copy_profile(self, source: str, target: str) -> bool:
        target = target.strip()
        if (not target or source not in self.profiles
                or target in self.profiles
                or len(self.profiles) >= self.max_profiles):
            return False
        self.profiles[target] = self.profiles[source].copy()
        return True

    def save_current_to_profile(self, name: str, data: Dict[str, Any]):
        if name not in self.profiles:
            return
        self.profiles[name].update({
            "game_path":       data.get("game_path", ""),
            "mod_folder_path": data.get("mod_folder_path", ""),
            "game_data_path":  data.get("game_data_path", ""),
            "launch_options":  data.get("launch_options", ""),
        })
