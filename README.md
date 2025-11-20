
# VEIN Mod Loader v1.0.0

A professional mod manager for the VEIN game with profiles, Steam integration, and easy mod management.

## Features
- **Profile Management** - Up to 10 profiles for different mod setups
- **Auto-Detection** - Finds Steam and VEIN installation automatically  
- **Steam Integration** - Shows Steam detection status with visual feedback
- **Easy Mod Control** - Enable/disable mods with one click or batch operations
- **Splash Screen** - Professional startup experience with VEIN branding
- **Custom Icons** - Branded with official VEIN game assets
- **Portable Config** - Choose where to store your configuration files
- **GitHub Integration** - Direct link to project repository

## Download & Installation

### Option 1: Standalone EXE (Recommended)
Download the latest `Vein Mod Loader.exe` from the releases page. No installation required - just run it!

**Hash Verification:**
```
SHA256: 81363216CC5A5E677A26F848F7B195B3785D5A87F380669856D2FCC60FEEC4C9
```

To verify the download:
```cmd
certutil -hashfile "Vein Mod Loader.exe" SHA256
```

### Option 2: Build from Source

#### Prerequisites
- Python 3.8 or higher
- Windows 10/11
- Git (optional)

#### Installation Steps

1. **Clone or download the source:**
```bash
git clone https://github.com/your-username/vein-mod-loader.git
cd vein-mod-loader
```

2. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run from source:**
```bash
python vein_app.py
```

#### Building Your Own EXE

1. **Follow installation steps above**

2. **Build using the build script (Recommended):**
```cmd
build.bat
```

3. **OR build manually:**
```bash
pyinstaller vein_app.spec --clean
```

4. **Your standalone EXE will be at:**
```
dist/Vein Mod Loader.exe
```

5. **Test the build:**
```cmd
test.bat
```

6. **Generate SHA256 hash for verification:**
```cmd
certutil -hashfile "dist/Vein Mod Loader.exe" SHA256
```

**The resulting EXE is completely standalone and can run on any Windows machine without Python installed.**

## How to Use

### First Time Setup
1. Run `Vein Mod Loader.exe`
2. Click **"Auto-Detect"** to find your VEIN game installation
3. Set your mod folder (or let it create one in Documents)
4. Verify all paths are correct

### Managing Mods
- **Enable/Disable**: Double-click mods or use the buttons
- **Batch Operations**: Use "Enable All" or "Disable All"
- **Search**: Filter mods using the search box
- **Status**: ✅ = Enabled, ❌ = Disabled

### Using Profiles
1. Go to **"Profiles"** tab
2. Click **"New Profile"** and give it a name
3. Set up your mods for this profile
4. Switch between profiles using the dropdown
5. Each profile remembers its mod configuration

### Settings & Configuration
- **Launch Options**: Add custom game launch arguments
- **Config Location**: Change where settings are stored
- **GitHub**: Access the project repository

## System Requirements

### Minimum Requirements
- **OS**: Windows 10 (64-bit)
- **Memory**: 100MB RAM
- **Storage**: 50MB free space
- **Other**: VEIN game installed

### Recommended Requirements  
- **OS**: Windows 11 (64-bit)
- **Memory**: 200MB RAM
- **Storage**: 500MB free space (for mod storage)
- **Other**: Steam installed with VEIN

## File Structure

```
Vein Mod Loader/
├── img/
│   ├── VEIN.ico          # Application icon (256x256)
│   ├── VEIN.png          # Window titlebar icon
│   ├── vein_splash.png   # Startup splash screen
│   └── github_icon.png   # GitHub button icon
├── vein_app.py           # Main application entry point
├── vein_core.py          # Core application logic & GUI
├── vein_config.py        # Configuration & profile management
├── vein_theme.py         # UI theming system
├── vein_app.spec         # PyInstaller build specification
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

## Configuration Files

By default, configuration is stored in:
```
%APPDATA%\VeinModLoader\
├── config.json          # Main configuration
└── backups/             # Automatic config backups
```

You can change this location in **Settings → Configuration Location**.

## Troubleshooting

### Common Issues

**"Game not found" error:**
- Ensure VEIN is installed
- Try clicking "Auto-Detect" 
- Manually browse to VEIN.exe location

**Mods not enabling:**
- Check game data path is correct (usually ends with \Content\Paks)
- Ensure you have write permissions to the game folder
- Verify mod files are .pak format

**Steam not detected:**
- Install Steam if not present
- Steam detection is optional but recommended

**Profile issues:**
- Profiles are limited to 10 maximum
- Default profile cannot be deleted
- Try restarting the application

### Getting Help

1. Check this README for common solutions
2. Visit the [GitHub Issues](https://github.com/placeholder/vein-mod-loader/issues) page
3. Include your system info and error details when reporting bugs

## Security & Verification

This application is digitally signed and safe. Always verify downloads:

1. **Check SHA256 hash** (see above)
2. **Scan with antivirus** if desired
3. **Download only from official sources**

The app requires Windows permissions for:
- Reading/writing mod files
- Accessing Steam registry keys
- Creating configuration folders
- Launching VEIN game

## Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Not affiliated with VEIN game developers.

## Version History

- **v1.0.0** - Initial release with profile system, Steam integration, and modern UI

---


