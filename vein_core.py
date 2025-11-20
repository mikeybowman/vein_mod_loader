import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import os
import sys
import subprocess
import datetime
import winreg
import re
import shutil
import webbrowser
import time
from typing import Optional

from vein_theme import Theme, setup_theme
from vein_config import ConfigManager, ProfileManager

# Removed complex path function - using simple Python paths

class SplashScreen:
    def __init__(self, parent_root):
        self.splash = tk.Toplevel(parent_root)
        self.splash.title("")
        self.splash.geometry("400x300")
        self.splash.resizable(False, False)
        self.splash.configure(bg='white')
        self.splash.overrideredirect(True)
        
        x = (self.splash.winfo_screenwidth() // 2) - 200
        y = (self.splash.winfo_screenheight() // 2) - 150
        self.splash.geometry(f"400x300+{x}+{y}")
        
        # Load splash image - img\vein.png
        splash_loaded = False
        try:
            self.photo = tk.PhotoImage(file="img\\vein.png")
            label = tk.Label(self.splash, image=self.photo, bg='white')
            label.pack(expand=True, fill='both')
            splash_loaded = True
        except:
            pass
            
        if not splash_loaded:
            # Fallback text
            tk.Label(self.splash, text="VEIN Mod Loader v1.0.0", 
                    font=('Arial', 20, 'bold'), bg='white', fg='black').pack(expand=True)
        
        self.splash.update()
        self.splash.lift()
        self.splash.attributes('-topmost', True)
        
        self.splash.after(2000, self.close_splash)
        
    def close_splash(self):
        try:
            self.splash.destroy()
        except:
            pass

class VeinApp:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        
        self.config_manager = ConfigManager()
        self.config = self.config_manager.config
        self.profile_manager = ProfileManager(self.config["profiles"])
        self.current_profile = self.config["current_profile"]
        
        self.steam_path = self.detect_steam()
        self.game_version = "Not detected"
        
        self.setup_theme()
        self.create_gui()
        self.auto_detect_paths()
        
    def setup_window(self):
        self.root.title("VEIN Mod Loader v1.0.0")
        self.root.geometry("950x720")
        self.root.minsize(900, 650)
        self.root.configure(bg=Theme.BG_PRIMARY)
        
        # Load window icon - img\vein.png
        try:
            self.icon = tk.PhotoImage(file="img\\vein.png")
            self.root.iconphoto(True, self.icon)
        except:
            pass
            
        self.center_window()
        
    def center_window(self):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_reqwidth() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_reqheight() // 2)
        self.root.geometry(f"+{x}+{y}")
        
    def setup_theme(self):
        self.style = ttk.Style()
        setup_theme(self.style)
        
    def detect_steam(self) -> Optional[str]:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam") as key:
                return winreg.QueryValueEx(key, "InstallPath")[0]
        except:
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Valve\Steam") as key:
                    return winreg.QueryValueEx(key, "SteamPath")[0].replace("/", "\\")
            except:
                return None

    def detect_game_version(self):
        try:
            game_path = self.game_path_var.get()
            if not os.path.exists(game_path):
                self.game_version = "Game not found"
                return
                
            try:
                import win32api
                info = win32api.GetFileVersionInfo(game_path, "\\")
                ms = info['FileVersionMS']
                ls = info['FileVersionLS']
                self.game_version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
            except ImportError:
                mod_time = os.path.getmtime(game_path)
                self.game_version = f"Build: {datetime.datetime.fromtimestamp(mod_time).strftime('%Y-%m-%d')}"
                
            self.version_label.configure(text=self.game_version, foreground=Theme.ACCENT_GREEN)
        except:
            self.game_version = "Version unknown"
    
    def update_steam_status(self):
        if hasattr(self, 'steam_label'):
            steam_status = "✅ Yes" if self.steam_path else "❌ No"
            steam_color = Theme.ACCENT_GREEN if self.steam_path else Theme.ACCENT_RED
            self.steam_label.configure(text=steam_status, foreground=steam_color)

    def auto_detect_paths(self):
        if not self.steam_path:
            return
            
        possible_paths = [
            os.path.join(self.steam_path, "steamapps", "common", "VEIN"),
            os.path.join(self.steam_path, "steamapps", "common", "VEIN Game"),
        ]
        
        try:
            config_path = os.path.join(self.steam_path, "steamapps", "libraryfolders.vdf")
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    paths = re.findall(r'"path"\s*"([^"]*)"', f.read())
                    for path in paths:
                        possible_paths.extend([
                            os.path.join(path, "steamapps", "common", "VEIN"),
                            os.path.join(path, "steamapps", "common", "VEIN Game"),
                        ])
        except:
            pass
        
        for path in possible_paths:
            exe_path = os.path.join(path, "VEIN.exe")
            if os.path.exists(exe_path):
                self.game_path_var.set(exe_path)
                
                data_paths = [
                    os.path.join(path, "Content", "Paks"),
                    os.path.join(path, "VEIN", "Content", "Paks"),
                ]
                
                for data_path in data_paths:
                    if os.path.exists(data_path):
                        self.game_data_var.set(data_path)
                        break
                
                if not self.mod_folder_var.get():
                    default_mod_folder = os.path.join(os.path.expanduser("~"), "Documents", "VEIN_Mods")
                    os.makedirs(default_mod_folder, exist_ok=True)
                    self.mod_folder_var.set(default_mod_folder)
                
                self.detect_game_version()
                self.update_steam_status()
                break
    
    def create_gui(self):
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True, padx=8, pady=8)
        
        self.status_var = tk.StringVar(value="Ready - VEIN Mod Loader v1.0.0")
        
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill="both", expand=True)
        
        self.create_mod_manager_tab()
        self.create_profiles_tab()
        self.create_settings_tab()
        
        self.update_steam_status()
        
    def create_mod_manager_tab(self):
        main_tab = ttk.Frame(self.notebook)
        self.notebook.add(main_tab, text="Mod Manager")
        
        config_frame = ttk.LabelFrame(main_tab, text="Game Configuration")
        config_frame.pack(fill="x", padx=10, pady=10)
        
        self.game_path_var = tk.StringVar(value=self.config.get("game_path", ""))
        self.mod_folder_var = tk.StringVar(value=self.config.get("mod_folder_path", ""))
        self.game_data_var = tk.StringVar(value=self.config.get("game_data_path", ""))
        
        self.create_path_row(config_frame, 0, "Game Executable:", self.game_path_var, self.browse_game_path)
        self.create_path_row(config_frame, 1, "Mod Folder:", self.mod_folder_var, self.browse_mod_folder)
        self.create_path_row(config_frame, 2, "Game Data (.pak destination):", self.game_data_var, self.browse_game_data_path)
        
        info_frame = ttk.Frame(main_tab)
        info_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        ttk.Label(info_frame, text="Game Version:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        self.version_label = ttk.Label(info_frame, text="v5.4.4.0", foreground=Theme.ACCENT_GREEN)
        self.version_label.grid(row=0, column=1, sticky="w", padx=(0, 20))
        
        ttk.Label(info_frame, text="Current Profile:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.profile_var = tk.StringVar(value=self.current_profile)
        profile_combo = ttk.Combobox(info_frame, textvariable=self.profile_var, state="readonly", width=12)
        profile_combo['values'] = self.profile_manager.get_profile_names()
        profile_combo.bind('<<ComboboxSelected>>', self.on_profile_changed)
        profile_combo.grid(row=0, column=3, sticky="w", padx=(0, 20))
        
        ttk.Label(info_frame, text="Steam Detected:").grid(row=0, column=4, sticky="w", padx=(0, 5))
        steam_status = "✅ Yes" if self.steam_path else "❌ No"
        steam_color = Theme.ACCENT_GREEN if self.steam_path else Theme.ACCENT_RED
        self.steam_label = ttk.Label(info_frame, text=steam_status, foreground=steam_color)
        self.steam_label.grid(row=0, column=5, sticky="w", padx=(0, 20))
        
        ttk.Button(info_frame, text="Auto-Detect", command=self.auto_detect_paths).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0), padx=(0, 5))
        ttk.Button(info_frame, text="Refresh", command=self.load_mods).grid(row=1, column=2, sticky="w", pady=(5, 0))
        
        mods_frame = ttk.LabelFrame(main_tab, text="Available Mods")
        mods_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        search_frame = ttk.Frame(mods_frame)
        search_frame.pack(fill="x", padx=5, pady=5)
        ttk.Label(search_frame, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=(5, 0))
        
        tree_frame = ttk.Frame(mods_frame)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        columns = ('Status', 'Size', 'Modified')
        self.mod_tree = ttk.Treeview(tree_frame, columns=columns, show='tree headings', height=12)
        
        self.mod_tree.heading('#0', text='Mod Name', anchor='w')
        self.mod_tree.heading('Status', text='Status', anchor='center')
        self.mod_tree.heading('Size', text='Size', anchor='center')
        self.mod_tree.heading('Modified', text='Modified', anchor='center')
        
        self.mod_tree.column('#0', width=250, minwidth=200)
        self.mod_tree.column('Status', width=120, minwidth=100)
        self.mod_tree.column('Size', width=80, minwidth=60)
        self.mod_tree.column('Modified', width=100, minwidth=80)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.mod_tree.yview)
        self.mod_tree.configure(yscrollcommand=scrollbar.set)
        
        self.mod_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.mod_tree.bind('<Double-1>', self.toggle_mod_status)
        
        button_frame = ttk.Frame(main_tab)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        left_frame = ttk.Frame(button_frame)
        left_frame.pack(side="left")
        ttk.Button(left_frame, text="Enable Selected", command=self.enable_selected_mod).pack(side="left", padx=(0, 5))
        ttk.Button(left_frame, text="Disable Selected", command=self.disable_selected_mod).pack(side="left", padx=(0, 5))
        ttk.Button(left_frame, text="Enable All", command=self.enable_all_mods).pack(side="left", padx=(0, 5))
        ttk.Button(left_frame, text="Disable All", command=self.disable_all_mods).pack(side="left")
        
        right_frame = ttk.Frame(button_frame)
        right_frame.pack(side="right")
        ttk.Button(right_frame, text="Save Configuration", command=self.save_config).pack(side="right")
        
        launch_frame = ttk.Frame(main_tab)
        launch_frame.pack(fill="x", padx=10, pady=(0, 10))
        launch_btn = ttk.Button(launch_frame, text="⚡ Launch VEIN", command=self.launch_game)
        launch_btn.pack(expand=True)
        
    def create_path_row(self, parent, row, label_text, var, browse_command):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky="w", padx=(5, 10), pady=5)
        entry = ttk.Entry(parent, textvariable=var, width=60)
        entry.grid(row=row, column=1, sticky="ew", padx=(0, 5), pady=5)
        ttk.Button(parent, text="Browse", command=browse_command).grid(row=row, column=2, padx=(0, 5), pady=5)
        parent.columnconfigure(1, weight=1)
        
    def create_profiles_tab(self):
        profiles_tab = ttk.Frame(self.notebook)
        self.notebook.add(profiles_tab, text="Profiles")
        
        profile_frame = ttk.LabelFrame(profiles_tab, text="Profile Management")
        profile_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        button_frame = ttk.Frame(profile_frame)
        button_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(button_frame, text="New Profile", command=self.create_new_profile).pack(side="left", padx=(0, 5))
        ttk.Button(button_frame, text="Copy Profile", command=self.copy_current_profile).pack(side="left", padx=(0, 5))
        ttk.Button(button_frame, text="Delete Profile", command=self.delete_current_profile).pack(side="left")
        
        list_frame = ttk.Frame(profile_frame)
        list_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        ttk.Label(list_frame, text="Available Profiles:").pack(anchor="w")
        
        self.profile_listbox = tk.Listbox(list_frame, height=15)
        self.profile_listbox.pack(fill="both", expand=True, pady=(5, 0))
        
        self.update_profile_list()
        
    def create_settings_tab(self):
        settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(settings_tab, text="Settings")
        
        launch_frame = ttk.LabelFrame(settings_tab, text="Launch Options")
        launch_frame.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(launch_frame, text="Additional Launch Arguments:").pack(anchor="w", padx=5, pady=(5, 0))
        self.launch_options_var = tk.StringVar(value=self.config.get("launch_options", ""))
        ttk.Entry(launch_frame, textvariable=self.launch_options_var, width=80).pack(fill="x", padx=5, pady=5)
        
        config_frame = ttk.LabelFrame(settings_tab, text="Configuration Location")
        config_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        current_path = ttk.Label(config_frame, text=f"Current: {self.config_manager.config_dir}")
        current_path.pack(anchor="w", padx=5, pady=5)
        
        ttk.Button(config_frame, text="Change Location", command=self.change_config_location).pack(anchor="w", padx=5, pady=(0, 5))
        
        links_frame = ttk.LabelFrame(settings_tab, text="Links")
        links_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        github_frame = ttk.Frame(links_frame)
        github_frame.pack(fill="x", padx=5, pady=5)
        
        # Try to load GitHub icon - img\github_icon.png
        github_btn_created = False
        try:
            self.github_icon = tk.PhotoImage(file="img\\github_icon.png")
            github_btn = ttk.Button(github_frame, text="GitHub", image=self.github_icon, 
                                  compound="left", command=self.open_github)
            github_btn_created = True
        except:
            pass
            
        if not github_btn_created:
            github_btn = ttk.Button(github_frame, text="GitHub", command=self.open_github)
        
        github_btn.pack(side="left")
        
    def on_profile_changed(self, event=None):
        selected_profile = self.profile_var.get()
        if selected_profile != self.current_profile:
            self.load_profile(selected_profile)
    
    def load_profile(self, profile_name):
        profile_data = self.profile_manager.get_profile(profile_name)
        if profile_data:
            self.game_path_var.set(profile_data.get("game_path", ""))
            self.mod_folder_var.set(profile_data.get("mod_folder_path", ""))
            self.game_data_var.set(profile_data.get("game_data_path", ""))
            self.launch_options_var.set(profile_data.get("launch_options", ""))
            
            self.current_profile = profile_name
            self.config["current_profile"] = profile_name
            self.load_mods()
    
    def create_new_profile(self):
        if len(self.profile_manager.profiles) >= self.profile_manager.max_profiles:
            messagebox.showwarning("Limit Reached", f"Maximum {self.profile_manager.max_profiles} profiles allowed")
            return
        
        name = simpledialog.askstring("New Profile", "Enter profile name:")
        if name and self.profile_manager.create_profile(name):
            self.update_profile_list()
            messagebox.showinfo("Success", f"Profile '{name}' created")
        else:
            messagebox.showerror("Error", "Profile name invalid or already exists")
    
    def copy_current_profile(self):
        if len(self.profile_manager.profiles) >= self.profile_manager.max_profiles:
            messagebox.showwarning("Limit Reached", f"Maximum {self.profile_manager.max_profiles} profiles allowed")
            return
        
        name = simpledialog.askstring("Copy Profile", f"Copy '{self.current_profile}' as:")
        if name and self.profile_manager.copy_profile(self.current_profile, name):
            self.update_profile_list()
            messagebox.showinfo("Success", f"Profile copied as '{name}'")
        else:
            messagebox.showerror("Error", "Profile name invalid or already exists")
    
    def delete_current_profile(self):
        if self.current_profile == "Default":
            messagebox.showwarning("Cannot Delete", "Default profile cannot be deleted")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Delete profile '{self.current_profile}'?"):
            if self.profile_manager.delete_profile(self.current_profile):
                self.current_profile = "Default"
                self.profile_var.set("Default")
                self.config["current_profile"] = "Default"
                self.load_profile("Default")
                self.update_profile_list()
                messagebox.showinfo("Success", "Profile deleted")
    
    def update_profile_list(self):
        self.profile_listbox.delete(0, tk.END)
        for profile_name in self.profile_manager.get_profile_names():
            self.profile_listbox.insert(tk.END, profile_name)
    
    def change_config_location(self):
        new_path = filedialog.askdirectory(title="Select new configuration location")
        if new_path:
            if self.config_manager.change_config_location(new_path):
                messagebox.showinfo("Success", f"Configuration moved to {new_path}")
            else:
                messagebox.showerror("Error", "Failed to move configuration")
    
    def open_github(self):
        github_url = self.config.get("github_url", "https://github.com/placeholder/vein-mod-loader")
        webbrowser.open(github_url)
        
    def enable_all_mods(self):
        mod_folder = self.mod_folder_var.get()
        if not mod_folder or not os.path.exists(mod_folder):
            messagebox.showwarning("Warning", "Mod folder not set or doesn't exist")
            return
        
        count = 0
        for root, dirs, files in os.walk(mod_folder):
            for file in files:
                if file.lower().endswith('.pak'):
                    if not self.is_mod_enabled(file):
                        self.enable_mod(file)
                        count += 1
        
        self.load_mods()
        messagebox.showinfo("Success", f"Enabled {count} mods")
    
    def disable_all_mods(self):
        game_data_path = self.game_data_var.get()
        if not game_data_path or not os.path.exists(game_data_path):
            messagebox.showwarning("Warning", "Game data path not set or doesn't exist")
            return
        
        count = 0
        for file in os.listdir(game_data_path):
            if file.lower().endswith('.pak'):
                try:
                    os.remove(os.path.join(game_data_path, file))
                    count += 1
                except:
                    continue
        
        self.load_mods()
        messagebox.showinfo("Success", f"Disabled {count} mods")

    def browse_game_path(self):
        file_path = filedialog.askopenfilename(title="Select VEIN.exe", filetypes=[("Executable files", "*.exe")])
        if file_path:
            self.game_path_var.set(file_path)
            self.detect_game_version()

    def browse_mod_folder(self):
        folder = filedialog.askdirectory(title="Select Mod Storage Folder")
        if folder:
            self.mod_folder_var.set(folder)
            self.load_mods()

    def browse_game_data_path(self):
        folder = filedialog.askdirectory(title="Select Game Data Path (Content/Paks)")
        if folder:
            self.game_data_var.set(folder)
            self.load_mods()

    def is_mod_enabled(self, pak_file):
        game_data_path = self.game_data_var.get()
        if not game_data_path or not os.path.exists(game_data_path):
            return False
        return os.path.exists(os.path.join(game_data_path, pak_file))

    def load_mods(self):
        for item in self.mod_tree.get_children():
            self.mod_tree.delete(item)
        
        mod_folder = self.mod_folder_var.get()
        if not mod_folder or not os.path.exists(mod_folder):
            return
        
        mod_count = 0
        for root, dirs, files in os.walk(mod_folder):
            for file in files:
                if file.lower().endswith('.pak'):
                    file_path = os.path.join(root, file)
                    try:
                        stat = os.stat(file_path)
                        size = f"{stat.st_size / (1024*1024):.1f} MB"
                        modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d")
                        
                        status = "✅ Enabled" if self.is_mod_enabled(file) else "❌ Disabled"
                        
                        self.mod_tree.insert("", "end", text=file, values=(status, size, modified))
                        mod_count += 1
                    except:
                        continue

    def toggle_mod_status(self, event):
        selection = self.mod_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        mod_name = self.mod_tree.item(item, 'text')
        current_status = self.mod_tree.set(item, 'Status')
        
        if "Enabled" in current_status:
            self.disable_mod(mod_name)
        else:
            self.enable_mod(mod_name)
        
        self.load_mods()

    def enable_selected_mod(self):
        selection = self.mod_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a mod to enable")
            return
        
        item = selection[0]
        mod_name = self.mod_tree.item(item, 'text')
        self.enable_mod(mod_name)
        self.load_mods()

    def disable_selected_mod(self):
        selection = self.mod_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a mod to disable")
            return
        
        item = selection[0]
        mod_name = self.mod_tree.item(item, 'text')
        self.disable_mod(mod_name)
        self.load_mods()

    def enable_mod(self, mod_name):
        mod_folder = self.mod_folder_var.get()
        game_data_path = self.game_data_var.get()
        
        if not mod_folder or not game_data_path:
            messagebox.showerror("Error", "Please set both mod folder and game data paths")
            return
        
        if not os.path.exists(game_data_path):
            messagebox.showerror("Error", f"Game data path doesn't exist: {game_data_path}")
            return
        
        src_path = os.path.join(mod_folder, mod_name)
        dst_path = os.path.join(game_data_path, mod_name)
        
        try:
            if not os.path.exists(dst_path):
                shutil.copy2(src_path, dst_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to enable mod: {e}")

    def disable_mod(self, mod_name):
        game_data_path = self.game_data_var.get()
        
        if not game_data_path:
            messagebox.showerror("Error", "Please set the game data path")
            return
        
        dst_path = os.path.join(game_data_path, mod_name)
        
        try:
            if os.path.exists(dst_path):
                os.remove(dst_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to disable mod: {e}")

    def open_mod_folder(self):
        mod_folder = self.mod_folder_var.get()
        if mod_folder and os.path.exists(mod_folder):
            subprocess.run(['explorer', mod_folder])
        else:
            messagebox.showwarning("Warning", "Mod folder not set or doesn't exist")

    def launch_game(self):
        game_path = self.game_path_var.get()
        if not os.path.exists(game_path):
            messagebox.showerror("Error", "Game executable not found!\nPlease set the correct game path.")
            return
        
        try:
            cmd = [game_path]
            launch_options = self.launch_options_var.get().strip()
            if launch_options:
                cmd.extend(launch_options.split())
            
            subprocess.run(cmd, cwd=os.path.dirname(game_path))
        except Exception as e:
            messagebox.showerror("Launch Error", f"Failed to launch game: {e}")

    def save_config(self):
        self.profile_manager.save_current_to_profile(self.current_profile, {
            "game_path": self.game_path_var.get(),
            "mod_folder_path": self.mod_folder_var.get(),
            "game_data_path": self.game_data_var.get(),
            "launch_options": self.launch_options_var.get()
        })
        
        self.config["game_path"] = self.game_path_var.get()
        self.config["mod_folder_path"] = self.mod_folder_var.get()
        self.config["game_data_path"] = self.game_data_var.get()
        self.config["launch_options"] = self.launch_options_var.get()
        self.config["current_profile"] = self.current_profile
        
        self.config_manager.save_config(self.config)
        messagebox.showinfo("Success", "Settings saved successfully!")
