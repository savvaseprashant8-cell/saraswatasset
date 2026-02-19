# Saraswat Assets - Android APK Build Guide

## Quick Start - Build APK Using GitHub Actions

Since Windows doesn't support building Android APKs natively, we use GitHub Actions:

### Steps to Build:

1. **Create a GitHub Repository**
   - Go to https://github.com and create a new repository
   - Upload all files from this folder to the repository

2. **The Workflow is Already Set Up!**
   - I've created `.github/workflows/build.yml` which will automatically build the APK

3. **Run the Build**
   - Go to your repository on GitHub
   - Click on "Actions" tab
   - Click on "Build Android APK" workflow
   - Click "Run workflow" button
   - Wait for the build to complete (may take 5-10 minutes)

4. **Download the APK**
   - After build completes, click on the run
   - Scroll down to "Artifacts"
   - Download "saraswat-assets-apk"

5. **Install on Phone**
   - Transfer the APK to your phone
   - Enable "Install from unknown sources" in phone settings
   - Open the APK file to install

## Running Locally (Desktop)

If you just want to test the app on your computer:

```bash
python main.py
```

This will open the desktop version of the app.

## Files in This Project

- `app.py` - Kivy mobile app (for APK build)
- `main.py` - Desktop Tkinter app (works on Windows)
- `app.kv` - Kivy UI layout
- `buildozer.spec` - Buildozer configuration
- `Saraswat_Assets.xlsx` - Your asset data

## Default Login

- Username: `admin`
- Password: `123`

## Need Help?

If you encounter issues, check the GitHub Actions logs for error messages.
