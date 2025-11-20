import tkinter as tk
import os
import sys

def main():
    if os.name != 'nt':
        print("This application is designed for Windows systems.")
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
        print("Make sure all required files are present")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")

if __name__ == "__main__":
    main()
