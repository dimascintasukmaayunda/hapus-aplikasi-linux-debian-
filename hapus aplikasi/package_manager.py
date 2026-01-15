#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Package Manager Module for Linux App Uninstaller
Handles all package-related operations using apt/dpkg
"""

import subprocess
import re
import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class PackageInfo:
    """Data class for package information"""
    name: str
    status: str
    description: str
    version: str
    size: int
    priority: str
    section: str
    maintainer: str
    dependencies: List[str]
    depends_on: List[str]
    required_by: List[str]


class PackageManager:
    """Handles all package management operations"""
    
    def __init__(self):
        self.apt_prefix = "sudo apt"
        self.dpkg_prefix = "sudo dpkg"
    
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
                timeout=120
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def get_all_packages(self) -> List[PackageInfo]:
        """
        Get list of all installed packages
        
        Returns:
            List of PackageInfo objects
        """
        packages = []
        
        # Get list of installed packages with detailed info
        cmd = "dpkg-query -W -f='${Package} ${Status}\n' --showformat='${Package}\t${Status}\t${Description}\t${Version}\t${Installed-Size}\t${Priority}\t${Section}\t${Maintainer}\n' 2>/dev/null"
        
        success, stdout, stderr = self._run_command(cmd)
        
        if success and stdout:
            for line in stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split('\t')
                    if len(parts) >= 3:
                        package = PackageInfo(
                            name=parts[0] if len(parts) > 0 else "",
                            status=parts[1] if len(parts) > 1 else "unknown",
                            description=parts[2] if len(parts) > 2 else "",
                            version=parts[3] if len(parts) > 3 else "",
                            size=int(parts[4]) if len(parts) > 4 and parts[4].isdigit() else 0,
                            priority=parts[5] if len(parts) > 5 else "",
                            section=parts[6] if len(parts) > 6 else "",
                            maintainer=parts[7] if len(parts) > 7 else "",
                            dependencies=[],
                            depends_on=[],
                            required_by=[]
                        )
                        packages.append(package)
        
        return packages
    
    def get_installed_packages(self) -> List[PackageInfo]:
        """
        Get only installed (not removed) packages
        
        Returns:
            List of installed PackageInfo objects
        """
        all_packages = self.get_all_packages()
        installed = [p for p in all_packages if 'installed' in p.status.lower()]
        return installed
    
    def search_packages(self, query: str) -> List[PackageInfo]:
        """
        Search packages by name or description
        
        Args:
            query: Search term
            
        Returns:
            List of matching PackageInfo objects
        """
        query = query.lower()
        all_packages = self.get_all_packages()
        
        matching = []
        for pkg in all_packages:
            if (query in pkg.name.lower() or 
                query in pkg.description.lower() or
                query in pkg.section.lower()):
                matching.append(pkg)
        
        return matching
    
    def get_package_info(self, package_name: str) -> Optional[PackageInfo]:
        """
        Get detailed information about a specific package
        
        Args:
            package_name: Name of the package
            
        Returns:
            PackageInfo object or None if not found
        """
        all_packages = self.get_all_packages()
        
        for pkg in all_packages:
            if pkg.name == package_name:
                # Get dependencies
                pkg.depends_on = self.get_depends_on(package_name)
                pkg.required_by = self.get_required_by(package_name)
                return pkg
        
        return None
    
    def get_depends_on(self, package_name: str) -> List[str]:
        """
        Get list of packages that this package depends on
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of dependency package names
        """
        deps = []
        cmd = f"apt-cache depends {package_name} 2>/dev/null"
        success, stdout, stderr = self._run_command(cmd)
        
        if success and stdout:
            for line in stdout.split('\n'):
                if 'Depends:' in line:
                    dep = line.replace('Depends:', '').strip()
                    if dep:
                        deps.append(dep)
        
        return deps
    
    def get_required_by(self, package_name: str) -> List[str]:
        """
        Get list of packages that require this package
        
        Args:
            package_name: Name of the package
            
        Returns:
            List of packages that depend on this package
        """
        required = []
        cmd = f"apt-cache rdepends {package_name} 2>/dev/null"
        success, stdout, stderr = self._run_command(cmd)
        
        if success and stdout:
            lines = stdout.split('\n')
            for line in lines[1:]:  # Skip first line (package name)
                if line.strip():
                    required.append(line.strip())
        
        return required
    
    def remove_package(self, package_name: str, purge: bool = False) -> Tuple[bool, str]:
        """
        Remove a package
        
        Args:
            package_name: Name of the package to remove
            purge: If True, also remove configuration files
            
        Returns:
            Tuple of (success, message)
        """
        if purge:
            cmd = f"{self.apt_prefix} purge {package_name} -y"
        else:
            cmd = f"{self.apt_prefix} remove {package_name} -y"
        
        success, stdout, stderr = self._run_command(cmd)
        
        if success:
            action = "purged" if purge else "removed"
            return True, f"Package '{package_name}' successfully {action}"
        else:
            return False, f"Failed to remove {package_name}: {stderr}"
    
    def auto_remove(self) -> Tuple[bool, str]:
        """
        Run apt autoremove to clean up unused packages
        
        Returns:
            Tuple of (success, message)
        """
        cmd = f"{self.apt_prefix} autoremove -y"
        success, stdout, stderr = self._run_command(cmd)
        
        if success:
            return True, "Auto-remove completed successfully"
        else:
            return False, f"Auto-remove failed: {stderr}"
    
    def clean_cache(self) -> Tuple[bool, str]:
        """
        Clean apt cache
        
        Returns:
            Tuple of (success, message)
        """
        cmd = f"{self.apt-prefix} clean"
        success, stdout, stderr = self._run_command(cmd)
        
        if success:
            return True, "Apt cache cleaned successfully"
        else:
            return False, f"Cache clean failed: {stderr}"
    
    def get_package_size(self, package_name: str) -> int:
        """
        Get the installed size of a package in KB
        
        Args:
            package_name: Name of the package
            
        Returns:
            Size in KB, 0 if not found
        """
        cmd = f"dpkg-query -W -f='${{Installed-Size}}' {package_name} 2>/dev/null"
        success, stdout, stderr = self._run_command(cmd)
        
        if success and stdout.strip().isdigit():
            return int(stdout.strip())
        
        return 0
    
    def is_system_critical(self, package_name: str) -> bool:
        """
        Check if a package is system critical
        
        Args:
            package_name: Name of the package
            
        Returns:
            True if system critical, False otherwise
        """
        # List of critical system packages
        critical_packages = [
            'linux-image', 'linux-headers', 'grub', 'systemd',
            'apt', 'dpkg', 'gcc', 'make', 'bash', 'coreutils',
            'init', 'systemd-swap', 'runit', 's6', 'openrc'
        ]
        
        for critical in critical_packages:
            if package_name.startswith(critical) or package_name == critical:
                return True
        
        return False
    
    def get_recommended_packages(self) -> List[str]:
        """
        Get list of packages that are recommended to keep
        
        Returns:
            List of package names
        """
        # Common essential packages for desktop environment
        essential = [
            'apt', 'dpkg', 'bash', 'coreutils', 'systemd',
            ' libc6', 'gcc-?', 'python3', 'perl',
            'network-manager', 'wpasupplicant', 'wireless-tools',
            'xserver-xorg', 'x11-common', 'libx11',
            'iceweasel', 'firefox', 'chromium',
            'desktop-base', 'task-desktop', 'antix-core'
        ]
        return essential
    
    def check_package_exists(self, package_name: str) -> bool:
        """
        Check if a package is installed
        
        Args:
            package_name: Name of the package
            
        Returns:
            True if installed, False otherwise
        """
        cmd = f"dpkg-query -W -f='${{Status}}' {package_name} 2>/dev/null"
        success, stdout, stderr = self._run_command(cmd)
        
        return success and 'installed' in stdout.lower()


if __name__ == "__main__":
    # Test the package manager
    pm = PackageManager()
    
    print("Testing Package Manager...")
    print(f"Total packages: {len(pm.get_all_packages())}")
    print(f"Installed packages: {len(pm.get_installed_packages())}")
    
    # Test search
    results = pm.search_packages("python")
    print(f"Python packages found: {len(results)}")
    
    # Test package info
    if results:
        info = pm.get_package_info(results[0].name)
        if info:
            print(f"\nFirst package: {info.name}")
            print(f"Description: {info.description}")
            print(f"Version: {info.version}")

