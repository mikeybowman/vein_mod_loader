# Developer Installation Guide

## Prerequisites
- Python 3.8 or higher
- Windows 10/11 (64-bit recommended)
- Git (optional but recommended)

## Quick Start

### 1. Get the Source Code
```bash
# Option A: Clone with Git
git clone https://github.com/your-username/vein-mod-loader.git
cd vein-mod-loader

# Option B: Download ZIP and extract
# Then navigate to the extracted folder
```

### 2. Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### 3. Run from Source
```bash
# Run the application directly
python vein_app.py
```

## Building Standalone EXE

### Option A: Use Build Script (Windows)
```cmd
# Run the automated build script
build.bat
```

### Option B: Manual Build
```bash
# Build with PyInstaller
pyinstaller vein_app.spec --clean

# Your EXE will be at:
# dist/Vein Mod Loader.exe
```

## Verification

### Generate SHA256 Hash
```bash
# Windows
certutil -hashfile "dist/Vein Mod Loader.exe" SHA256

# PowerShell
Get-FileHash "dist/Vein Mod Loader.exe" -Algorithm SHA256

# Linux/Mac (if cross-building)
sha256sum "dist/Vein Mod Loader.exe"
```

## Development Setup

### Project Structure
```
vein-mod-loader/
├── img/                  # Application assets
├── vein_app.py          # Main entry point
├── vein_core.py         # Core application logic
├── vein_config.py       # Configuration management
├── vein_theme.py        # UI theming
├── vein_app.spec        # PyInstaller configuration
├── version_info.py      # Windows version metadata
├── requirements.txt     # Python dependencies
├── build.bat           # Build automation script
├── INSTALL.md          # This file
└── README.md           # User documentation
```

### Testing
```bash
# Run the app in development mode
python vein_app.py

# Test different configurations
# - Try with/without Steam installed
# - Test profile creation/switching
# - Verify mod enable/disable functionality
```

## Troubleshooting Build Issues

### Common Problems

**"PyInstaller not found"**
```bash
pip install --upgrade pyinstaller
```

**"win32api not found"**
```bash
pip install --upgrade pywin32
```

**"Module not found" during build**
- Add missing modules to `hiddenimports` in `vein_app.spec`

**EXE fails to start**
- Check Windows Defender/antivirus exclusions
- Run with `--debug` flag in spec file for more info

### Build Optimization

To reduce EXE size:
```python
# In vein_app.spec, add to excludes:
excludes=[
    'matplotlib', 'numpy', 'scipy', 'pandas',
    'IPython', 'jupyter', 'notebook', 'sphinx',
    'pytest', 'PIL', 'cv2'
]
```

## Distribution

### Creating Release
1. Build the EXE
2. Generate SHA256 hash
3. Test on clean Windows VM
4. Create GitHub release with:
   - `Vein Mod Loader.exe`
   - SHA256 hash in release notes
   - Source code archive

### Security Notes
- Always build on a clean, trusted system
- Verify all dependencies are legitimate
- Test on multiple Windows versions
- Consider code signing for distribution

## Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Make changes and test thoroughly
4. Commit: `git commit -am 'Add new feature'`
5. Push: `git push origin feature-name`
6. Create Pull Request

### Code Style
- Follow PEP 8 Python style guide
- Use meaningful variable names
- Add comments for complex logic
- Test on different Windows versions

## Support

For development issues:
- Check this installation guide
- Review PyInstaller documentation
- Open GitHub issue with build logs
