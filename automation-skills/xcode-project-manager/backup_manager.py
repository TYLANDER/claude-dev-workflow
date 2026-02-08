#!/usr/bin/env python3
"""
Manage backups for Xcode project files
"""

import argparse
import shutil
import json
from pathlib import Path
from datetime import datetime
import hashlib


class BackupManager:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.pbxproj_path = self.project_path / "project.pbxproj"
        self.backup_dir = self.project_path / ".backups"
        self.manifest_path = self.backup_dir / "manifest.json"
        self.manifest = {}
        
        # Create backup directory
        self.backup_dir.mkdir(exist_ok=True)
        
        # Load manifest
        if self.manifest_path.exists():
            with open(self.manifest_path, 'r') as f:
                self.manifest = json.load(f)
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Get SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def backup(self, description: str = "") -> str:
        """Create a new backup"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"project.pbxproj.{timestamp}"
        backup_path = self.backup_dir / backup_name
        
        # Copy file
        shutil.copy2(self.pbxproj_path, backup_path)
        
        # Update manifest
        self.manifest[timestamp] = {
            "file": backup_name,
            "date": datetime.now().isoformat(),
            "description": description,
            "hash": self._get_file_hash(self.pbxproj_path),
            "size": self.pbxproj_path.stat().st_size
        }
        
        # Save manifest
        with open(self.manifest_path, 'w') as f:
            json.dump(self.manifest, f, indent=2)
        
        return str(backup_path)
    
    def list_backups(self):
        """List all backups"""
        backups = []
        for timestamp, info in sorted(self.manifest.items(), reverse=True):
            backups.append({
                "timestamp": timestamp,
                "date": info["date"],
                "description": info.get("description", ""),
                "size": info["size"],
                "file": info["file"]
            })
        return backups
    
    def restore(self, timestamp: str):
        """Restore from a backup"""
        if timestamp not in self.manifest:
            raise ValueError(f"Backup not found: {timestamp}")
        
        backup_info = self.manifest[timestamp]
        backup_path = self.backup_dir / backup_info["file"]
        
        if not backup_path.exists():
            raise FileNotFoundError(f"Backup file missing: {backup_path}")
        
        # Create safety backup of current state
        self.backup("Before restore")
        
        # Restore file
        shutil.copy2(backup_path, self.pbxproj_path)
        
        return True
    
    def clean_old_backups(self, keep_count: int = 10):
        """Remove old backups, keeping the most recent ones"""
        backups = self.list_backups()
        
        if len(backups) <= keep_count:
            return 0
        
        removed = 0
        for backup in backups[keep_count:]:
            backup_path = self.backup_dir / self.manifest[backup["timestamp"]]["file"]
            if backup_path.exists():
                backup_path.unlink()
            del self.manifest[backup["timestamp"]]
            removed += 1
        
        # Save updated manifest
        with open(self.manifest_path, 'w') as f:
            json.dump(self.manifest, f, indent=2)
        
        return removed
    
    def verify_backup(self, timestamp: str) -> bool:
        """Verify backup integrity"""
        if timestamp not in self.manifest:
            return False
        
        backup_info = self.manifest[timestamp]
        backup_path = self.backup_dir / backup_info["file"]
        
        if not backup_path.exists():
            return False
        
        # Check hash if available
        if "hash" in backup_info:
            current_hash = self._get_file_hash(backup_path)
            return current_hash == backup_info["hash"]
        
        return True


def main():
    parser = argparse.ArgumentParser(description='Manage Xcode project backups')
    parser.add_argument('--project', required=True, help='Path to .xcodeproj')
    parser.add_argument('--action', choices=['backup', 'list', 'restore', 'clean', 'verify'],
                       required=True, help='Action to perform')
    parser.add_argument('--description', help='Backup description')
    parser.add_argument('--timestamp', help='Timestamp for restore/verify')
    parser.add_argument('--keep', type=int, default=10, help='Number of backups to keep')
    
    args = parser.parse_args()
    
    manager = BackupManager(args.project)
    
    if args.action == 'backup':
        backup_path = manager.backup(args.description or "Manual backup")
        print(f"✅ Backup created: {backup_path}")
        
    elif args.action == 'list':
        backups = manager.list_backups()
        if not backups:
            print("No backups found")
        else:
            print(f"Found {len(backups)} backups:")
            for backup in backups:
                desc = f" - {backup['description']}" if backup['description'] else ""
                size_kb = backup['size'] / 1024
                print(f"{backup['timestamp']}: {backup['date']} ({size_kb:.1f} KB){desc}")
                
    elif args.action == 'restore':
        if not args.timestamp:
            print("Error: --timestamp required for restore")
            sys.exit(1)
        try:
            manager.restore(args.timestamp)
            print(f"✅ Restored from backup: {args.timestamp}")
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            sys.exit(1)
            
    elif args.action == 'clean':
        removed = manager.clean_old_backups(args.keep)
        print(f"🧹 Removed {removed} old backups")
        
    elif args.action == 'verify':
        if not args.timestamp:
            print("Error: --timestamp required for verify")
            sys.exit(1)
        if manager.verify_backup(args.timestamp):
            print(f"✅ Backup {args.timestamp} is valid")
        else:
            print(f"❌ Backup {args.timestamp} is corrupted or missing")


if __name__ == "__main__":
    main()
