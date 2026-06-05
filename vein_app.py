import tkinter as tk
import os
import sys


def resource_path(relative_path):
    # Works both for dev and PyInstaller --onefile builds
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def main():
    if os.name != 'nt':
        print("This application is Windows only.")
        return

    try:
        from vein_core import VeinApp, SplashScreen

        root = tk.Tk()
        root.withdraw()

        splash = SplashScreen(root)

        def show_main_app():
            root.deiconify()
            app = VeinApp(root)

            def on_closing():
                app.save_config()
                root.destroy()

            root.protocol("WM_DELETE_WINDOW", on_closing)

        root.after(2500, show_main_app)
        root.mainloop()

    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure all required files are present.")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")


if __name__ == "__main__":
    main()
