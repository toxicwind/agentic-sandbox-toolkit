#!/usr/bin/env python3
"""
wii_auto_installer.py - Auto-install Wii homebrew from zip to SD card
Based on the conversation: user extracted zip to SD but got "replace Meta.xml"
and no homebrew channel appeared. This fixes that.
"""
import os, zipfile, shutil, json
from pathlib import Path

class WiiAutoInstaller:
    def __init__(self, zip_path, sd_mount='/media/sd'):
        self.zip_path = zip_path
        self.sd_mount = sd_mount
        self.log = []

    def detect_sd(self):
        """Auto-detect SD card mount points"""
        possible = [
            '/media/sd',
            '/media/kimi/sd',
            '/mnt/sd',
            '/run/media/kimi/sd',
            '/Volumes/SD',
        ]
        for p in possible:
            if os.path.exists(p):
                return p
        # Try to find any mounted removable device
        for root, dirs, files in os.walk('/media'):
            for d in dirs:
                if 'sd' in d.lower() or 'card' in d.lower():
                    return os.path.join(root, d)
        return None

    def verify_zip(self):
        """Check zip has proper structure"""
        with zipfile.ZipFile(self.zip_path, 'r') as zf:
            files = zf.namelist()

        has_apps = any('apps/' in f for f in files)
        has_bootmii = any('bootmii/' in f for f in files)

        return {
            'valid': has_apps,
            'has_apps': has_apps,
            'has_bootmii': has_bootmii,
            'total_files': len(files),
        }

    def install(self, sd_path=None):
        """Install to SD card"""
        if sd_path is None:
            sd_path = self.detect_sd()

        if not sd_path:
            return {'success': False, 'error': 'No SD card detected'}

        if not os.path.exists(sd_path):
            return {'success': False, 'error': f'SD path not found: {sd_path}'}

        # Extract zip to temp
        temp_dir = '/mnt/agents/.newfolder/wii_extract'
        os.makedirs(temp_dir, exist_ok=True)

        with zipfile.ZipFile(self.zip_path, 'r') as zf:
            zf.extractall(temp_dir)

        # Find the root of extracted content
        extracted_root = temp_dir
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            if os.path.isdir(item_path):
                if os.path.exists(os.path.join(item_path, 'apps')):
                    extracted_root = item_path
                    break

        # Copy to SD
        copied = []
        for root, dirs, files in os.walk(extracted_root):
            for f in files:
                src = os.path.join(root, f)
                rel = os.path.relpath(src, extracted_root)
                dst = os.path.join(sd_path, rel)

                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                copied.append(rel)

        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)

        return {
            'success': True,
            'sd_path': sd_path,
            'files_copied': len(copied),
            'files': copied[:20],  # First 20
        }

    def create_meta(self):
        """Create installation metadata"""
        meta = {
            'installer_version': '1.0.0',
            'zip_path': self.zip_path,
            'sd_mount': self.sd_mount,
            'timestamp': time.time(),
        }
        return meta

if __name__ == '__main__':
    import argparse, time
    p = argparse.ArgumentParser()
    p.add_argument('zip', help='Wii homebrew zip file')
    p.add_argument('--sd', default=None, help='SD card mount point')
    args = p.parse_args()

    installer = WiiAutoInstaller(args.zip)

    # Verify
    verify = installer.verify_zip()
    print(f"Zip verification: {verify}")

    if not verify['valid']:
        print("ERROR: Zip does not contain apps/ directory")
        sys.exit(1)

    # Install
    result = installer.install(args.sd)
    print(json.dumps(result, indent=2))
