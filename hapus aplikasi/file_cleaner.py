#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Cleaner Module for Linux App Uninstaller
Handles cleanup of residual files after package removal
"""

import os
import glob
import shutil
import subprocess
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass


@dataclass
class FileInfo:
    """Data class for file information"""
    path: str
    size: int
    is_directory: bool
    file_type: str


class FileCleaner:
    """Handles cleanup of residual files after package removal"""
    
    def __init__(self):
        self.home_dir = os.path.expanduser("~")
        self.etc_dir = "/etc"
        self.var_dir = "/var"
        self.cache_dir = "/var/cache"
        self.log_dir = "/var/log"
        self.config_home = os.path.expanduser("~/.config")
        self.cache_home = os.path.expanduser("~/.cache")
    
    def _run_command(self, command: str) -> Tuple[bool, str, str]:
        """
        Run a shell command and return success status, stdout, stderr
        
        Args:
            command: Shell command to execute
            
        Returns:
            Tuple of (success, stdout, stderr)
        """
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def get_file_size(self, path: str) -> int:
        """
        Get the size of a file or directory in bytes
        
        Args:
            path: Path to file or directory
            
        Returns:
            Size in bytes, 0 if not found
        """
        if not os.path.exists(path):
            return 0
        
        if os.path.isfile(path):
            return os.path.getsize(path)
        elif os.path.isdir(path):
            total = 0
            for dirpath, dirnames, filenames in os.walk(path):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    if os.path.exists(fp):
                        total += os.path.getsize(fp)
            return total
        
        return 0
    
    def format_size(self, size_bytes: int) -> str:
        """
        Format bytes to human readable format
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted string (e.g., "2.5 MB")
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    def find_config_files(self, package_name: str) -> List[FileInfo]:
        """
        Find configuration files associated with a package
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of FileInfo objects for config files
        """
        config_files = []
        
        # Search in /etc for package configs
        etc_patterns = [
            f"/etc/{package_name}*",
            f"/etc/{package_name}/**",
            f"/etc/*/{package_name}*",
        ]
        
        for pattern in etc_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="config"
                    )
                    config_files.append(info)
        
        # Search in user's config directory
        user_config_patterns = [
            f"{self.config_home}/{package_name}*",
            f"{self.config_home}/{package_name}/**",
            f"{self.config_home}/*{package_name}*",
        ]
        
        for pattern in user_config_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="user_config"
                    )
                    config_files.append(info)
        
        return config_files
    
    def find_cache_files(self, package_name: str) -> List[FileInfo]:
        """
        Find cache files associated with a package
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of FileInfo objects for cache files
        """
        cache_files = []
        
        # Search in system cache
        cache_patterns = [
            f"{self.cache_dir}/{package_name}*",
            f"{self.cache_dir}/{package_name}/**",
        ]
        
        for pattern in cache_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="system_cache"
                    )
                    cache_files.append(info)
        
        # Search in user's cache directory
        user_cache_patterns = [
            f"{self.cache_home}/{package_name}*",
            f"{self.cache_home}/{package_name}/**",
            f"{self.cache_home}/*{package_name}*",
        ]
        
        for pattern in user_cache_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="user_cache"
                    )
                    cache_files.append(info)
        
        return cache_files
    
    def find_log_files(self, package_name: str) -> List[FileInfo]:
        """
        Find log files associated with a package
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of FileInfo objects for log files
        """
        log_files = []
        
        log_patterns = [
            f"{self.log_dir}/{package_name}*",
            f"{self.log_dir}/{package_name}/**",
            f"{self.log_dir}/*{package_name}*",
        ]
        
        for pattern in log_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="log"
                    )
                    log_files.append(info)
        
        return log_files
    
    def find_user_data(self, package_name: str) -> List[FileInfo]:
        """
        Find user data files associated with a package
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of FileInfo objects for user data files
        """
        user_data = []
        
        # Search in home directory
        home_patterns = [
            f"{self.home_dir}/.{package_name}*",
            f"{self.home_dir}/.{package_name}/**",
            f"{self.home_dir}/.{package_name}",
            f"{self.home_dir}/Documents/{package_name}*",
            f"{self.home_dir}/.local/share/{package_name}*",
            f"{self.home_dir}/.local/share/{package_name}/**",
        ]
        
        for pattern in home_patterns:
            matches = glob.glob(pattern, recursive=True)
            for match in matches:
                if os.path.exists(match):
                    info = FileInfo(
                        path=match,
                        size=self.get_file_size(match),
                        is_directory=os.path.isdir(match),
                        file_type="user_data"
                    )
                    user_data.append(info)
        
        # Search for common app data locations
        app_data_patterns = [
            f"{self.home_dir}/.local/share/{package_name}",
            f"{self.home_dir}/.config/{package_name}",
            f"{self.home_dir}/.cache/{package_name}",
        ]
        
        for pattern in app_data_patterns:
            if os.path.exists(pattern):
                info = FileInfo(
                    path=pattern,
                    size=self.get_file_size(pattern),
                    is_directory=True,
                    file_type="app_data"
                )
                user_data.append(info)
        
        return user_data
    
    def find_all_residual_files(self, package_name: str) -> Dict[str, List[FileInfo]]:
        """
        Find all residual files for a package
        
        Args:
            package_name: Name of the package
            
        Returns:
            Dictionary with categories of files
        """
        return {
            'config': self.find_config_files(package_name),
            'cache': self.find_cache_files(package_name),
            'logs': self.find_log_files(package_name),
            'user_data': self.find_user_data(package_name)
        }
    
    def get_total_residual_size(self, package_name: str) -> int:
        """
        Calculate total size of residual files
        
        Args:
            package_name: Name of the package
            
        Returns:
            Total size in bytes
        """
        all_files = self.find_all_residual_files(package_name)
        total = 0
        
        for category_files in all_files.values():
            for file_info in category_files:
                total += file_info.size
        
        return total
    
    def remove_file(self, path: str) -> Tuple[bool, str]:
        """
        Remove a single file or directory
        
        Args:
            path: Path to file or directory
            
        Returns:
            Tuple of (success, message)
        """
        if not os.path.exists(path):
            return False, f"Path does not exist: {path}"
        
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
                return True, f"Directory removed: {path}"
            else:
                os.remove(path)
                return True, f"File removed: {path}"
        except PermissionError:
            # Try with sudo
            cmd = f"sudo rm -rf '{path}'"
            success, stdout, stderr = self._run_command(cmd)
            if success:
                return True, f"Removed with sudo: {path}"
            else:
                return False, f"Failed to remove {path}: {stderr}"
        except Exception as e:
            return False, f"Error removing {path}: {str(e)}"
    
    def clean_package_residuals(self, package_name: str, 
                               clean_config: bool = True,
                               clean_cache: bool = True,
                               clean_logs: bool = True,
                               clean_user_data: bool = True) -> Tuple[bool, str, int]:
        """
        Clean all residual files for a package
        
        Args:
            package_name: Name of the package
            clean_config: Whether to clean config files
            clean_cache: Whether to clean cache files
            clean_logs: Whether to clean log files
            clean_user_data: Whether to clean user data
            
        Returns:
            Tuple of (success, message, files_removed)
        """
        all_files = self.find_all_residual_files(package_name)
        files_removed = 0
        total_size = 0
        
        categories = []
        if clean_config:
            categories.append('config')
        if clean_cache:
            categories.append('cache')
        if clean_logs:
            categories.append('logs')
        if clean_user_data:
            categories.append('user_data')
        
        for category in categories:
            for file_info in all_files[category]:
                success, message = self.remove_file(file_info.path)
                if success:
                    files_removed += 1
                    total_size += file_info.size
        
        if files_removed > 0:
            return True, f"Cleaned {files_removed} files ({self.format_size(total_size)})", files_removed
        else:
            return True, "No residual files found", 0
    
    def clean_dpkg_leftovers(self) -> Tuple[bool, str, int]:
        """
        Clean dpkg leftover files (orphaned package info)
        
        Returns:
            Tuple of (success, message, files_removed)
        """
        files_removed = 0
        
        # Check for dpkg status backup issues
        dpkg_dirs = [
            "/var/lib/dpkg/info",
            "/var/lib/dpkg/updates",
            "/var/lib/dpkg/alternatives"
        ]
        
        # Look for .list files without packages
        info_dir = "/var/lib/dpkg/info"
        if os.path.exists(info_dir):
            for f in os.listdir(info_dir):
                if f.endswith('.list'):
                    pkg_name = f[:-5]  # Remove .list extension
                    # Check if package is still installed
                    cmd = f"dpkg-query -W -f='${{Status}}' {pkg_name} 2>/dev/null"
                    success, stdout, stderr = self._run_command(cmd)
                    
                    if not success or 'installed' not in stdout.lower():
                        # Orphaned file, try to remove
                        list_path = os.path.join(info_dir, f)
                        if os.path.exists(list_path):
                            try:
                                os.remove(list_path)
                                files_removed += 1
                            except:
                                pass
        
        return True, f"Cleaned {files_removed} dpkg leftover files", files_removed
    
    def clean_apt_cache(self) -> Tuple[bool, str]:
        """
        Clean apt cache directory
        
        Returns:
            Tuple of (success, message)
        """
        cache_path = "/var/cache/apt"
        
        if not os.path.exists(cache_path):
            return True, "No apt cache found"
        
        try:
            total_size = self.get_file_size(cache_path)
            shutil.rmtree(cache_path)
            os.makedirs(cache_path, exist_ok=True)
            return True, f"Cleaned apt cache ({self.format_size(total_size)})"
        except PermissionError:
            cmd = "sudo apt clean"
            success, stdout, stderr = self._run_command(cmd)
            if success:
                return True, "Cleaned apt cache with sudo"
            else:
                return False, f"Failed to clean apt cache: {stderr}"
        except Exception as e:
            return False, f"Error cleaning apt cache: {str(e)}"
    
    def get_cleanable_locations(self) -> Dict[str, int]:
        """
        Get list of common cleanable locations with their sizes
        
        Returns:
            Dictionary of paths and their sizes
        """
        locations = {
            "/var/cache/apt": 0,
            "/var/cache/debconf": 0,
            "/var/log": 0,
            f"{self.home_dir}/.cache": 0,
            f"{self.config_home}/.cache": 0,
        }
        
        for path in locations:
            if os.path.exists(path):
                locations[path] = self.get_file_size(path)
        
        return locations


if __name__ == "__main__":
    # Test the file cleaner
    fc = FileCleaner()
    
    print("Testing File Cleaner...")
    
    # Test with a sample package
    test_package = "python3"
    
    print(f"\nSearching for residual files for: {test_package}")
    all_files = fc.find_all_residual_files(test_package)
    
    for category, files in all_files.items():
        if files:
            print(f"\n{category.upper()} ({len(files)} files):")
            for f in files:
                print(f"  - {f.path} ({fc.format_size(f.size)})")
    
    total_size = fc.get_total_residual_size(test_package)
    print(f"\nTotal residual size: {fc.format_size(total_size)}")
    
    print("\n" + "="*50)
    print("Cleanable system locations:")
    locations = fc.get_cleanable_locations()
    for path, size in locations.items():
        print(f"  {path}: {fc.format_size(size)}")

