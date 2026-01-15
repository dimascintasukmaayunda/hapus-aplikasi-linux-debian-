# 📋 Project Plan: Linux Package Uninstaller GUI Tool

## 🎯 Project Objective
Create a Python-based GUI tool for AntiX/Debian Linux that:
- Lists installed applications with search/filter functionality
- Uninstalls packages permanently using apt/dpkg
- Cleans up residual files (config files, cache, user data)
- Provides a user-friendly interface with progress tracking
- Supports bulk uninstallation

---

## 📁 File Structure
```
/home/AYUNDA/Documents/hapus aplikasi/
├── uninstaller_gui.py          # Main GUI application
├── package_manager.py          # Package management logic
├── file_cleaner.py            # Residual file cleanup logic
├── requirements.txt           # Dependencies
├── setup.sh                   # Installation script
└── README.md                  # Documentation
```

---

## 🔧 Core Components

### 1. package_manager.py
**Purpose**: Handle all package-related operations
**Features**:
- `get_installed_packages()` - List all installed packages
- `search_packages(query)` - Search packages by name
- `get_package_info(package_name)` - Get detailed package info
- `remove_package(package_name, purge=False)` - Remove package
- `get_dependent_packages(package_name)` - Check dependencies

**Commands used**:
- `dpkg-query -W -f='${Package} ${Status}\n' --showformat='${Package} ${Status}\n'`
- `apt-cache depends <package>`
- `apt-get remove [--purge] <package>`

### 2. file_cleaner.py
**Purpose**: Clean residual files after uninstallation
**Features**:
- `find_config_files(package_name)` - Locate config files
- `find_cache_files(package_name)` - Find cache directories
- `find_user_data(package_name)` - Search user home for leftovers
- `clean_package(package_name)` - Comprehensive cleanup
- `get_package_size(package_name)` - Calculate space used

**Paths to clean**:
- `/etc/<package>*` - Configuration files
- `~/.cache/<package>*` - Cache
- `~/.config/<package>*` - User config
- `/var/cache/<package>*` - System cache
- `/var/log/<package>*` - Logs

### 3. uninstaller_gui.py
**Purpose**: Main GUI interface using tkinter
**Features**:
- Main window with search bar
- Package list with filtering
- Package info panel (size, description, dependencies)
- Remove/Purge buttons
- Progress bar with status updates
- Confirmation dialogs
- Bulk selection support

**GUI Layout**:
```
┌─────────────────────────────────────────────────────┐
│ App Uninstaller Tool                          [X]   │
├─────────────────────────────────────────────────────┤
│ [Search packages...     ] [Search] [Clear]         │
├─────────────────────────────────────────────────────┤
│ ┌──────────────────────┐  ┌──────────────────────┐ │
│ │ Package List         │  │ Package Details      │ │
│ │ [x] package1         │  │ Name: package1       │ │
│ │ [ ] package2         │  │ Size: 2.5 MB         │ │
│ │ [x] package3         │  │ Status: installed    │ │
│ │                      │  │ Desc: Description    │ │
│ └──────────────────────┘  └──────────────────────┘ │
├─────────────────────────────────────────────────────┤
│ [Remove] [Remove + Purge] [Cancel]           [?] MB │
└─────────────────────────────────────────────────────┘
```

---

## 🎨 Design Decisions

### GUI Framework
- **tkinter** (python3-tk) - Built-in, no external dependencies
- **ttk** for modern themed widgets
- Custom styling for better appearance

### Color Scheme
- Background: Light gray (#f0f0f0)
- Primary: Blue (#3498db)
- Danger: Red (#e74c3c)
- Success: Green (#2ecc71)
- Text: Dark gray (#333333)

### Safety Features
1. Confirmation dialog before any removal
2. Warning for system-critical packages
3. Preview of files to be deleted
4. Undo capability (via apt history)
5. Root privilege check

---

## 📦 Dependencies

**System packages** (to be installed):
- `python3-tk` - GUI framework
- `bleachbit` - Advanced cleaning (optional)

**Python packages**: None (using standard library)

---

## 🚀 Implementation Steps

### Step 1: Create package_manager.py
- [ ] Implement package listing
- [ ] Add search functionality
- [ ] Implement removal with purge option
- [ ] Add dependency checking

### Step 2: Create file_cleaner.py
- [ ] Implement config file finder
- [ ] Add cache cleanup
- [ ] Implement user data search
- [ ] Add size calculation

### Step 3: Create uninstaller_gui.py
- [ ] Design main window with search icon/button
- [ ] Implement package treeview with auto-refresh after removal
- [ ] Add search/filter functionality with magnifying glass icon
- [ ] Create details panel
- [ ] **RED DELETE BUTTON** - Red color for uninstall button
- [ ] Implement progress tracking
- [ ] Add confirmation dialogs
- [ ] **Auto-remove from list** - Package disappears after successful removal

### Step 4: Create setup.sh
- [ ] Install python3-tk
- [ ] Set execute permissions
- [ ] Create desktop entry (optional)

### Step 5: Testing
- [ ] Test package listing
- [ ] Test search functionality
- [ ] Test removal (on test packages)
- [ ] Verify file cleanup

---

## ⚠️ Important Notes

1. **Requires sudo/root privileges** - Application needs to run with admin rights
2. **System packages warning** - Will warn before removing critical packages
3. **Backup recommendation** - Advise users to backup important data
4. **Irreversible action** - Purge removes ALL traces including configs

---

## 🔄 Future Enhancements (Optional)
- Integration with BleachBit for deep cleaning
- Package history viewer
- Undo last operation
- Bulk operations from file
- System snapshot before removal

---

## 📝 Author & Version
- **Version**: 1.0
- **Created**: 2024
- **Platform**: AntiX/Debian Linux

