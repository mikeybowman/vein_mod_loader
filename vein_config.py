import json
import os
import datetime
from typing import Dict, Any, List

class ConfigManager:
    def __init__(self, custom_config_path=None):
        if custom_config_path:
            self.config_dir = custom_config_path
        else:
            self.config_dir = os.path.join(os.environ['APPDATA'], 'VeinModLoader')
        
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_file = os.path.join(self.config_dir, 'config.json')
        self.config = self.load_config()
        
    def get_default_config(self) -> Dict[str, Any]:
        return {
            "game_path": "",
            "mod_folder_path": "",
            "game_data_path": "",
            "launch_options": "",
            "current_profile": "Default",
            "config_location": self.config_dir,
            "github_url": "https://github.com/placeholder/vein-mod-loader",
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
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    default_config = self.get_default_config()
                    default_config.update(loaded_config)
                    return default_config
        except Exception as e:
            print(f"Error loading config: {e}")
        
        return self.get_default_config()
    
    def save_config(self, config: Dict[str, Any]):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def change_config_location(self, new_path):
        old_config = self.config.copy()
        try:
            os.makedirs(new_path, exist_ok=True)
            new_config_file = os.path.join(new_path, 'config.json')
            
            with open(new_config_file, 'w', encoding='utf-8') as f:
                json.dump(old_config, f, indent=4, ensure_ascii=False)
            
            try:
                os.remove(self.config_file)
            except:
                pass
            
            self.config_dir = new_path
            self.config_file = new_config_file
            self.config["config_location"] = new_path
            
            return True
        except Exception as e:
            print(f"Error changing config location: {e}")
            return False

class ProfileManager:
    def __init__(self, profiles_data: Dict[str, Any]):
        self.profiles = profiles_data
        self.max_profiles = 10
    
    def get_profile_names(self):
        return list(self.profiles.keys())
    
    def get_profile(self, name: str) -> Dict[str, Any]:
        return self.profiles.get(name, {})
    
    def create_profile(self, name: str) -> bool:
        if len(self.profiles) >= self.max_profiles:
            return False
        
        if name in self.profiles or not name.strip():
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
        if len(self.profiles) >= self.max_profiles:
            return False
            
        if source not in self.profiles or target in self.profiles or not target.strip():
            return False
        
        self.profiles[target] = self.profiles[source].copy()
        return True
    
    def save_current_to_profile(self, profile_name: str, current_config: Dict[str, Any]):
        if profile_name in self.profiles:
            self.profiles[profile_name].update({
                "game_path": current_config.get("game_path", ""),
                "mod_folder_path": current_config.get("mod_folder_path", ""),
                "game_data_path": current_config.get("game_data_path", ""),
                "launch_options": current_config.get("launch_options", ""),
            })
    
    def load_profile_to_current(self, profile_name: str) -> Dict[str, Any]:
        if profile_name in self.profiles:
            return self.profiles[profile_name].copy()
        return {}
