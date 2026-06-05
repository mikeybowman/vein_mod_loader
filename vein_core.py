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
import threading
import urllib.request
import urllib.error
import json

from vein_theme import Theme, setup_theme
from vein_config import ConfigManager, ProfileManager

VERSION = "2.0.0"
GITHUB_URL = "https://github.com/mikeybowman/vein_mod_loader"
GITHUB_API = "https://api.github.com/repos/mikeybowman/vein_mod_loader/releases/latest"


def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


class SplashScreen:
    def __init__(self, parent_root):
        self.splash = tk.Toplevel(parent_root)
        self.splash.title("")
        self.splash.resizable(False, False)
        self.splash.configure(bg='black')
        self.splash.overrideredirect(True)

        img_path = resource_path(os.path.join("img", "vein_splash.png"))
        self.photo = None

        try:
            self.photo = tk.PhotoImage(file=img_path)
            w = self.photo.width()
            h = self.photo.height()
            x = (self.splash.winfo_screenwidth() // 2) - (w // 2)
            y = (self.splash.winfo_screenheight() // 2) - (h // 2)
            self.splash.geometry(f"{w}x{h}+{x}+{y}")
            tk.Label(self.splash, image=self.photo, bg='black', bd=0).pack()
        except Exception:
            w, h = 400, 260
            x = (self.splash.winfo_screenwidth() // 2) - (w // 2)
            y = (self.splash.winfo_screenheight() // 2) - (h // 2)
            self.splash.geometry(f"{w}x{h}+{x}+{y}")
            tk.Label(
                self.splash,
                text=f"VEIN Mod Loader\nv{VERSION}",
                font=('Segoe UI', 22, 'bold'),
                bg='black', fg='white', justify='center'
            ).pack(expand=True)

        self.splash.update()
        self.splash.lift()
        self.splash.attributes('-topmost', True)
        self.splash.after(2000, self._close)

    def _close(self):
        try:
            self.splash.destroy()
        except Exception:
            pass


class VeinApp:
    def __init__(self, root):
        self.root = root

        # Internal mod registry: fname -> full source path
        self._mod_registry = {}

        self.setup_window()

        self.config_manager = ConfigManager()
        self.config = self.config_manager.config
        self.profile_manager = ProfileManager(self.config["profiles"])
        self.current_profile = self.config["current_profile"]

        self.steam_path = self._detect_steam()

        self.setup_theme()
        self.create_gui()
        self.auto_detect_paths()
        self.load_mods()

        # Check for updates in background
        threading.Thread(target=self._check_for_updates, daemon=True).start()

    def setup_window(self):
        self.root.title(f"VEIN Mod Loader v{VERSION}")
        self.root.geometry("970x740")
        self.root.minsize(900, 650)
        self.root.configure(bg=Theme.BG_PRIMARY)

        try:
            self.root.iconbitmap(resource_path(os.path.join("img", "VEIN.ico")))
        except Exception:
            try:
                self._icon = tk.PhotoImage(file=resource_path(os.path.join("img", "VEIN.png")))
                self.root.iconphoto(True, self._icon)
            except Exception:
                pass

        self._center_window()

    def _center_window(self):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_reqwidth() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_reqheight() // 2)
        self.root.geometry(f"+{x}+{y}")

    def setup_theme(self):
        self.style = ttk.Style()
        setup_theme(self.style)

    def _detect_steam(self):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam") as k:
                return winreg.QueryValueEx(k, "InstallPath")[0]
        except Exception:
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Valve\Steam") as k:
                return winreg.QueryValueEx(k, "SteamPath")[0].replace("/", "\\")
        except Exception:
            pass
        return None

    # -------------------------------------------------------------------------
    # GUI construction
    # -------------------------------------------------------------------------

    def create_gui(self):
        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True, padx=8, pady=(8, 0))

        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)

        self._build_mod_tab()
        self._build_profiles_tab()
        self._build_settings_tab()

        # Status bar
        sb = ttk.Frame(self.root)
        sb.pack(fill="x", padx=8, pady=4)
        self.status_var = tk.StringVar(value=f"Ready  —  VEIN Mod Loader v{VERSION}")
        ttk.Label(sb, textvariable=self.status_var, foreground=Theme.FG_SECONDARY,
                  font=('Segoe UI', 8)).pack(side="left")
        self.update_label = ttk.Label(sb, text="", foreground=Theme.ACCENT_GREEN,
                                      font=('Segoe UI', 8, 'bold'), cursor="hand2")
        self.update_label.pack(side="right")
        self.update_label.bind("<Button-1>", lambda e: webbrowser.open(GITHUB_URL + "/releases"))

    def _build_mod_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Mod Manager")

        # --- paths ---
        cfg = ttk.LabelFrame(tab, text="Game Configuration")
        cfg.pack(fill="x", padx=10, pady=10)

        self.game_path_var  = tk.StringVar(value=self.config.get("game_path", ""))
        self.mod_folder_var = tk.StringVar(value=self.config.get("mod_folder_path", ""))
        self.game_data_var  = tk.StringVar(value=self.config.get("game_data_path", ""))

        self._path_row(cfg, 0, "Game Executable:",           self.game_path_var,  self.browse_game_path)
        self._path_row(cfg, 1, "Mod Folder:",                self.mod_folder_var, self.browse_mod_folder)
        self._path_row(cfg, 2, "Game Data (.pak destination):", self.game_data_var, self.browse_game_data)

        # --- info bar ---
        info = ttk.Frame(tab)
        info.pack(fill="x", padx=10, pady=(0, 6))

        ttk.Label(info, text="Game Version:").grid(row=0, column=0, sticky="w", padx=(0, 4))
        self.version_label = ttk.Label(info, text="Not detected", foreground=Theme.FG_SECONDARY)
        self.version_label.grid(row=0, column=1, sticky="w", padx=(0, 16))

        ttk.Label(info, text="Profile:").grid(row=0, column=2, sticky="w", padx=(0, 4))
        self.profile_var = tk.StringVar(value=self.current_profile)
        self.profile_combo = ttk.Combobox(info, textvariable=self.profile_var,
                                          state="readonly", width=14)
        self.profile_combo['values'] = self.profile_manager.get_profile_names()
        self.profile_combo.bind('<<ComboboxSelected>>', self._on_profile_changed)
        self.profile_combo.grid(row=0, column=3, sticky="w", padx=(0, 16))

        ttk.Label(info, text="Steam:").grid(row=0, column=4, sticky="w", padx=(0, 4))
        self.steam_label = ttk.Label(info, text="")
        self.steam_label.grid(row=0, column=5, sticky="w", padx=(0, 16))
        self._refresh_steam_label()

        ttk.Button(info, text="Auto-Detect", command=self.auto_detect_paths).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        ttk.Button(info, text="Refresh List", command=self.load_mods).grid(
            row=1, column=2, sticky="w", pady=(4, 0))

        # --- mod list ---
        mods = ttk.LabelFrame(tab, text="Available Mods")
        mods.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        sf = ttk.Frame(mods)
        sf.pack(fill="x", padx=5, pady=5)
        ttk.Label(sf, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._apply_filter)
        ttk.Entry(sf, textvariable=self.search_var, width=32).pack(side="left", padx=(5, 0))

        mod_count_frame = ttk.Frame(sf)
        mod_count_frame.pack(side="right")
        self.mod_count_var = tk.StringVar(value="")
        ttk.Label(mod_count_frame, textvariable=self.mod_count_var,
                  foreground=Theme.FG_SECONDARY, font=('Segoe UI', 8)).pack()

        tf = ttk.Frame(mods)
        tf.pack(fill="both", expand=True, padx=5, pady=(0, 5))

        cols = ('Status', 'Size', 'Modified')
        self.mod_tree = ttk.Treeview(tf, columns=cols, show='tree headings', height=13)
        self.mod_tree.heading('#0',       text='Mod Name',  anchor='w')
        self.mod_tree.heading('Status',   text='Status',    anchor='center')
        self.mod_tree.heading('Size',     text='Size',      anchor='center')
        self.mod_tree.heading('Modified', text='Modified',  anchor='center')
        self.mod_tree.column('#0',       width=260, minwidth=180)
        self.mod_tree.column('Status',   width=120, minwidth=100)
        self.mod_tree.column('Size',     width=80,  minwidth=60)
        self.mod_tree.column('Modified', width=100, minwidth=80)

        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.mod_tree.yview)
        self.mod_tree.configure(yscrollcommand=vsb.set)
        self.mod_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.mod_tree.bind('<Double-1>', self._toggle_mod)
        self.mod_tree.bind('<Button-3>', self._context_menu)

        # --- buttons ---
        bf = ttk.Frame(tab)
        bf.pack(fill="x", padx=10, pady=(0, 6))

        left = ttk.Frame(bf)
        left.pack(side="left")
        ttk.Button(left, text="Enable Selected",  command=self.enable_selected).pack(side="left", padx=(0, 4))
        ttk.Button(left, text="Disable Selected", command=self.disable_selected).pack(side="left", padx=(0, 4))
        ttk.Button(left, text="Enable All",       command=self.enable_all).pack(side="left", padx=(0, 4))
        ttk.Button(left, text="Disable All",      command=self.disable_all).pack(side="left")

        right = ttk.Frame(bf)
        right.pack(side="right")

        ttk.Button(right, text="Save Configuration", command=self.save_config).pack(side="left")

        lf = ttk.Frame(tab)
        lf.pack(fill="x", padx=10, pady=(0, 8))
        ttk.Button(lf, text="⚡  Launch VEIN", command=self.launch_game).pack(expand=True, fill="x")

    def _path_row(self, parent, row, label, var, cmd):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(5, 8), pady=4)
        ttk.Entry(parent, textvariable=var, width=62).grid(row=row, column=1, sticky="ew", padx=(0, 4), pady=4)
        ttk.Button(parent, text="Browse", command=cmd).grid(row=row, column=2, padx=(0, 5), pady=4)
        parent.columnconfigure(1, weight=1)

    def _build_profiles_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Profiles")

        frame = ttk.LabelFrame(tab, text="Profile Management")
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        bf = ttk.Frame(frame)
        bf.pack(fill="x", padx=5, pady=5)
        ttk.Button(bf, text="New Profile",  command=self.new_profile).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text="Copy Profile", command=self.copy_profile).pack(side="left", padx=(0, 4))
        ttk.Button(bf, text="Delete Profile", command=self.delete_profile).pack(side="left")

        lf = ttk.Frame(frame)
        lf.pack(fill="both", expand=True, padx=5, pady=5)
        ttk.Label(lf, text="Double-click a profile to switch to it.").pack(anchor="w")

        self.profile_listbox = tk.Listbox(lf, height=15, selectmode=tk.SINGLE)
        self.profile_listbox.pack(fill="both", expand=True, pady=(4, 0))
        self.profile_listbox.bind('<Double-1>', self._listbox_switch_profile)

        self._refresh_profile_listbox()

    def _build_settings_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Settings")

        lf = ttk.LabelFrame(tab, text="Launch Options")
        lf.pack(fill="x", padx=10, pady=10)
        ttk.Label(lf, text="Additional Launch Arguments:").pack(anchor="w", padx=5, pady=(5, 0))
        self.launch_options_var = tk.StringVar(value=self.config.get("launch_options", ""))
        ttk.Entry(lf, textvariable=self.launch_options_var, width=80).pack(fill="x", padx=5, pady=5)
        ttk.Label(lf, text="e.g.  -windowed  -nointro  -fps=144",
                  foreground=Theme.FG_SECONDARY, font=('Segoe UI', 8)).pack(anchor="w", padx=5, pady=(0, 5))

        cf = ttk.LabelFrame(tab, text="Configuration Location")
        cf.pack(fill="x", padx=10, pady=(0, 10))
        self.config_loc_label = ttk.Label(cf, text=self.config_manager.config_dir,
                                           foreground=Theme.FG_SECONDARY)
        self.config_loc_label.pack(anchor="w", padx=5, pady=5)
        ttk.Button(cf, text="Change Location", command=self.change_config_location).pack(
            anchor="w", padx=5, pady=(0, 5))

        gf = ttk.LabelFrame(tab, text="Links")
        gf.pack(fill="x", padx=10, pady=(0, 10))
        ghf = ttk.Frame(gf)
        ghf.pack(fill="x", padx=5, pady=5)
        try:
            self._gh_icon = tk.PhotoImage(file=resource_path(os.path.join("img", "github_icon.png")))
            ttk.Button(ghf, text="  GitHub", image=self._gh_icon,
                       compound="left", command=self.open_github).pack(side="left")
        except Exception:
            ttk.Button(ghf, text="GitHub", command=self.open_github).pack(side="left")

    # -------------------------------------------------------------------------
    # Steam / version
    # -------------------------------------------------------------------------

    def _refresh_steam_label(self):
        if self.steam_path:
            self.steam_label.configure(text="✅ Yes", foreground=Theme.ACCENT_GREEN)
        else:
            self.steam_label.configure(text="❌ No", foreground=Theme.ACCENT_RED)

    def auto_detect_paths(self):
        if not self.steam_path:
            self._set_status("Steam not found — set paths manually.")
            return

        candidates = [
            os.path.join(self.steam_path, "steamapps", "common", "VEIN"),
            os.path.join(self.steam_path, "steamapps", "common", "VEIN Game"),
        ]

        try:
            vdf = os.path.join(self.steam_path, "steamapps", "libraryfolders.vdf")
            if os.path.exists(vdf):
                with open(vdf, 'r', encoding='utf-8') as f:
                    for p in re.findall(r'"path"\s+"([^"]*)"', f.read()):
                        candidates += [
                            os.path.join(p, "steamapps", "common", "VEIN"),
                            os.path.join(p, "steamapps", "common", "VEIN Game"),
                        ]
        except Exception:
            pass

        for path in candidates:
            exe = os.path.join(path, "VEIN.exe")
            if not os.path.exists(exe):
                continue

            if not self.game_path_var.get():
                self.game_path_var.set(exe)

            if not self.game_data_var.get():
                for sub in ["Content\\Paks", "VEIN\\Content\\Paks"]:
                    dp = os.path.join(path, sub)
                    if os.path.exists(dp):
                        self.game_data_var.set(dp)
                        break

            if not self.mod_folder_var.get():
                default = os.path.join(os.path.expandvars("%LOCALAPPDATA%"), "VEIN_Mods")
                os.makedirs(default, exist_ok=True)
                self.mod_folder_var.set(default)

            self._detect_game_version()
            self._refresh_steam_label()
            self._set_status("Game paths detected.")
            self.load_mods()
            return

        self._set_status("VEIN not found in Steam libraries.")

    def _detect_game_version(self):
        path = self.game_path_var.get()
        if not os.path.exists(path):
            self.version_label.configure(text="Not found", foreground=Theme.ACCENT_RED)
            return
        try:
            import win32api
            info = win32api.GetFileVersionInfo(path, "\\")
            ms, ls = info['FileVersionMS'], info['FileVersionLS']
            ver = (f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}"
                   f".{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}")
        except ImportError:
            ts = os.path.getmtime(path)
            ver = f"Build {datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')}"
        except Exception:
            ver = "Unknown"
        self.version_label.configure(text=ver, foreground=Theme.ACCENT_GREEN)

    # -------------------------------------------------------------------------
    # Mod loading / filtering
    # -------------------------------------------------------------------------

    def load_mods(self):
        self.mod_tree.delete(*self.mod_tree.get_children())
        self._mod_registry.clear()

        folder = self.mod_folder_var.get()
        if not folder or not os.path.exists(folder):
            self._set_status("Mod folder not set.")
            return

        found = 0
        for root, _, files in os.walk(folder):
            for fname in sorted(files):
                if not fname.lower().endswith('.pak'):
                    continue
                fpath = os.path.join(root, fname)
                self._mod_registry[fname] = fpath
                try:
                    st = os.stat(fpath)
                    size = f"{st.st_size / (1024 * 1024):.1f} MB"
                    mdate = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")
                    status = "✅ Enabled" if self._is_enabled(fname) else "❌ Disabled"
                    self.mod_tree.insert("", "end", text=fname, values=(status, size, mdate))
                    found += 1
                except Exception:
                    continue

        self.mod_count_var.set(f"{found} mod(s) found")
        self._set_status(f"Loaded {found} mod(s).")
        self._apply_filter()

    def _apply_filter(self, *_):
        term = self.search_var.get().lower().strip()
        for item in self.mod_tree.get_children():
            name = self.mod_tree.item(item, 'text').lower()
            if not term or term in name:
                self.mod_tree.reattach(item, '', 'end')
            else:
                self.mod_tree.detach(item)

    def _is_enabled(self, fname):
        dst = self.game_data_var.get()
        if not dst or not os.path.exists(dst):
            return False
        return os.path.exists(os.path.join(dst, fname))

    # -------------------------------------------------------------------------
    # Mod enable / disable
    # -------------------------------------------------------------------------

    def enable_mod(self, fname):
        game_data = self.game_data_var.get()
        if not game_data:
            messagebox.showerror("Error", "Game data path not set.")
            return False
        if not os.path.exists(game_data):
            messagebox.showerror("Error", f"Game data path doesn't exist:\n{game_data}")
            return False

        src = self._mod_registry.get(fname)
        if not src or not os.path.exists(src):
            messagebox.showerror("Error", f"Source file not found for: {fname}\nTry refreshing the mod list.")
            return False

        dst = os.path.join(game_data, fname)
        if os.path.exists(dst):
            return True  # already enabled
        try:
            shutil.copy2(src, dst)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to enable {fname}:\n{e}")
            return False

    def disable_mod(self, fname):
        game_data = self.game_data_var.get()
        if not game_data:
            messagebox.showerror("Error", "Game data path not set.")
            return False
        dst = os.path.join(game_data, fname)
        if not os.path.exists(dst):
            return True  # already disabled
        try:
            os.remove(dst)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to disable {fname}:\n{e}")
            return False

    def _toggle_mod(self, event):
        sel = self.mod_tree.selection()
        if not sel:
            return
        item = sel[0]
        fname = self.mod_tree.item(item, 'text')
        if "Enabled" in self.mod_tree.set(item, 'Status'):
            self.disable_mod(fname)
        else:
            self.enable_mod(fname)
        self.load_mods()

    def enable_selected(self):
        sel = self.mod_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a mod first.")
            return
        self.enable_mod(self.mod_tree.item(sel[0], 'text'))
        self.load_mods()

    def disable_selected(self):
        sel = self.mod_tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a mod first.")
            return
        self.disable_mod(self.mod_tree.item(sel[0], 'text'))
        self.load_mods()

    def enable_all(self):
        if not self._mod_registry:
            messagebox.showwarning("Warning", "No mods loaded.")
            return
        if not messagebox.askyesno("Enable All", f"Enable all {len(self._mod_registry)} mod(s)?"):
            return
        count = sum(1 for f in list(self._mod_registry) if self.enable_mod(f))
        self.load_mods()
        self._set_status(f"Enabled {count} mod(s).")

    def disable_all(self):
        game_data = self.game_data_var.get()
        if not game_data or not os.path.exists(game_data):
            messagebox.showwarning("Warning", "Game data path not set or doesn't exist.")
            return

        # Only remove files we know about — never touch files we didn't install
        known = set(self._mod_registry.keys())
        targets = [f for f in os.listdir(game_data)
                   if f.lower().endswith('.pak') and f in known]

        if not targets:
            messagebox.showinfo("Nothing to do", "No managed mods are currently enabled.")
            return

        if not messagebox.askyesno("Disable All", f"Disable {len(targets)} managed mod(s)?"):
            return

        count = sum(1 for f in targets if self.disable_mod(f))
        self.load_mods()
        self._set_status(f"Disabled {count} mod(s).")

    def _context_menu(self, event):
        item = self.mod_tree.identify_row(event.y)
        if not item:
            return
        self.mod_tree.selection_set(item)
        fname = self.mod_tree.item(item, 'text')
        enabled = "Enabled" in self.mod_tree.set(item, 'Status')

        menu = tk.Menu(self.root, tearoff=0)
        if enabled:
            menu.add_command(label="Disable Mod",
                             command=lambda f=fname: (self.disable_mod(f), self.load_mods()))
        else:
            menu.add_command(label="Enable Mod",
                             command=lambda f=fname: (self.enable_mod(f), self.load_mods()))


        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    # -------------------------------------------------------------------------
    # Browse
    # -------------------------------------------------------------------------

    def browse_game_path(self):
        p = filedialog.askopenfilename(title="Select VEIN.exe",
                                       filetypes=[("Executable files", "*.exe")])
        if p:
            self.game_path_var.set(p)
            self._detect_game_version()

    def browse_mod_folder(self):
        d = filedialog.askdirectory(title="Select Mod Storage Folder")
        if d:
            self.mod_folder_var.set(d)
            self.load_mods()

    def browse_game_data(self):
        d = filedialog.askdirectory(title="Select Game Data Folder (Content/Paks)")
        if d:
            self.game_data_var.set(d)
            self.load_mods()


    # -------------------------------------------------------------------------
    # Launch
    # -------------------------------------------------------------------------

    def launch_game(self):
        exe = self.game_path_var.get()
        if not exe or not os.path.exists(exe):
            messagebox.showerror("Error", "Game executable not found.\nCheck the path in Game Configuration.")
            return
        try:
            cmd = [exe]
            opts = self.launch_options_var.get().strip()
            if opts:
                cmd.extend(opts.split())
            proc = subprocess.Popen(cmd, cwd=os.path.dirname(exe))
            self._set_status(f"VEIN launched (PID {proc.pid}).")
        except Exception as e:
            messagebox.showerror("Launch Error", f"Failed to launch VEIN:\n{e}")

    # -------------------------------------------------------------------------
    # Profiles
    # -------------------------------------------------------------------------

    def _on_profile_changed(self, event=None):
        selected = self.profile_var.get()
        if selected != self.current_profile:
            # Save current state before switching
            self._save_to_profile(self.current_profile)
            self._switch_profile(selected)

    def _switch_profile(self, name):
        data = self.profile_manager.get_profile(name)
        if not data:
            return
        self.game_path_var.set(data.get("game_path", ""))
        self.mod_folder_var.set(data.get("mod_folder_path", ""))
        self.game_data_var.set(data.get("game_data_path", ""))
        self.launch_options_var.set(data.get("launch_options", ""))
        self.current_profile = name
        self.profile_var.set(name)
        self.config["current_profile"] = name
        self.load_mods()
        self._set_status(f"Switched to profile: {name}")

    def _listbox_switch_profile(self, event=None):
        sel = self.profile_listbox.curselection()
        if not sel:
            return
        name = self.profile_listbox.get(sel[0])
        if name != self.current_profile:
            self._save_to_profile(self.current_profile)
            self._switch_profile(name)
            self.profile_combo['values'] = self.profile_manager.get_profile_names()

    def _save_to_profile(self, name):
        self.profile_manager.save_current_to_profile(name, {
            "game_path":       self.game_path_var.get(),
            "mod_folder_path": self.mod_folder_var.get(),
            "game_data_path":  self.game_data_var.get(),
            "launch_options":  self.launch_options_var.get(),
        })

    def new_profile(self):
        if len(self.profile_manager.profiles) >= self.profile_manager.max_profiles:
            messagebox.showwarning("Limit", f"Max {self.profile_manager.max_profiles} profiles allowed.")
            return
        name = simpledialog.askstring("New Profile", "Profile name:")
        if not name:
            return
        if self.profile_manager.create_profile(name):
            self._refresh_profile_listbox()
            self.profile_combo['values'] = self.profile_manager.get_profile_names()
            self._set_status(f"Profile '{name}' created.")
        else:
            messagebox.showerror("Error", "Name is invalid or already in use.")

    def copy_profile(self):
        if len(self.profile_manager.profiles) >= self.profile_manager.max_profiles:
            messagebox.showwarning("Limit", f"Max {self.profile_manager.max_profiles} profiles allowed.")
            return
        name = simpledialog.askstring("Copy Profile", f"Copy '{self.current_profile}' as:")
        if not name:
            return
        if self.profile_manager.copy_profile(self.current_profile, name):
            self._refresh_profile_listbox()
            self.profile_combo['values'] = self.profile_manager.get_profile_names()
            self._set_status(f"Profile copied as '{name}'.")
        else:
            messagebox.showerror("Error", "Name is invalid or already in use.")

    def delete_profile(self):
        if self.current_profile == "Default":
            messagebox.showwarning("Cannot Delete", "The Default profile cannot be deleted.")
            return
        if not messagebox.askyesno("Confirm", f"Delete profile '{self.current_profile}'?"):
            return
        if self.profile_manager.delete_profile(self.current_profile):
            self._switch_profile("Default")
            self._refresh_profile_listbox()
            self.profile_combo['values'] = self.profile_manager.get_profile_names()
            self._set_status("Profile deleted.")

    def _refresh_profile_listbox(self):
        self.profile_listbox.delete(0, tk.END)
        for name in self.profile_manager.get_profile_names():
            self.profile_listbox.insert(tk.END, name)

    # -------------------------------------------------------------------------
    # Settings
    # -------------------------------------------------------------------------

    def change_config_location(self):
        new = filedialog.askdirectory(title="Select new configuration folder")
        if not new:
            return
        if self.config_manager.change_config_location(new):
            self.config_loc_label.configure(text=self.config_manager.config_dir)
            messagebox.showinfo("Done", f"Configuration moved to:\n{new}")
        else:
            messagebox.showerror("Error", "Failed to move configuration.")

    def open_github(self):
        webbrowser.open(self.config.get("github_url", GITHUB_URL))

    # -------------------------------------------------------------------------
    # Save
    # -------------------------------------------------------------------------

    def save_config(self):
        self._save_to_profile(self.current_profile)
        self.config.update({
            "game_path":       self.game_path_var.get(),
            "mod_folder_path": self.mod_folder_var.get(),
            "game_data_path":  self.game_data_var.get(),
            "launch_options":  self.launch_options_var.get(),
            "current_profile": self.current_profile,
            "profiles":        self.profile_manager.profiles,
        })
        self.config_manager.save_config(self.config)
        self._set_status("Configuration saved.")
        messagebox.showinfo("Saved", "Configuration saved.")

    # -------------------------------------------------------------------------
    # Update check
    # -------------------------------------------------------------------------

    def _check_for_updates(self):
        try:
            req = urllib.request.Request(GITHUB_API,
                                         headers={"User-Agent": f"VeinModLoader/{VERSION}"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
            latest = data.get("tag_name", "").lstrip("v")
            if latest and latest != VERSION:
                self.root.after(0, lambda: self.update_label.configure(
                    text=f"Update available: v{latest} — click to download"))
        except Exception:
            pass  # Silently skip — no internet, rate limited, whatever

    # -------------------------------------------------------------------------
    # Status bar
    # -------------------------------------------------------------------------

    def _set_status(self, msg):
        self.status_var.set(msg)
