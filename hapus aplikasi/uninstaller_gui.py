#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Linux App Uninstaller GUI
A user-friendly tool to remove applications and clean residual files on AntiX/Debian Linux

Features:
- Search packages with icon button
- Red delete button for removal
- Auto-remove from list after successful removal
- Clean residual files (config, cache, user data)
- Progress tracking
- System safety warnings
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from typing import List, Optional, Callable
import os

# Import our modules
from package_manager import PackageManager, PackageInfo
from file_cleaner import FileCleaner, FileInfo


class AppUninstallerGUI:
    """Main GUI class for the Application Uninstaller"""
    
    # Color scheme
    COLORS = {
        'bg_primary': '#f5f5f5',
        'bg_secondary': '#ffffff',
        'bg_frame': '#e8e8e8',
        'red_delete': '#dc3545',
        'red_delete_hover': '#c82333',
        'blue_primary': '#007bff',
        'blue_secondary': '#0056b3',
        'green_success': '#28a745',
        'green_success_hover': '#218838',
        'orange_warning': '#fd7e14',
        'text_primary': '#333333',
        'text_secondary': '#666666',
        'text_light': '#ffffff',
        'border': '#cccccc'
    }
    
    def __init__(self, root):
        """
        Initialize the GUI
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("🗑️ Linux App Uninstaller - Hapus Aplikasi Linux")
        self.root.geometry("1000x700")
        self.root.minsize(800, 500)
        
        # Initialize managers
        self.package_manager = PackageManager()
        self.file_cleaner = FileCleaner()
        
        # State
        self.all_packages: List[PackageInfo] = []
        self.filtered_packages: List[PackageInfo] = []
        self.selected_package: Optional[PackageInfo] = None
        self.is_loading = False
        
        # Setup UI
        self.setup_styles()
        self.create_widgets()
        self.load_packages()
        
        # Center window on screen
        self.center_window()
    
    def setup_styles(self):
        """Configure custom styles for ttk widgets"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure frame styles
        style.configure('Primary.TFrame', background=self.COLORS['bg_primary'])
        style.configure('Secondary.TFrame', background=self.COLORS['bg_secondary'])
        style.configure('Card.TFrame', background=self.COLORS['bg_secondary'], 
                       relief='raised', borderwidth=1)
        
        # Configure label styles
        style.configure('Title.TLabel', 
                       background=self.COLORS['bg_primary'],
                       foreground=self.COLORS['text_primary'],
                       font=('Arial', 14, 'bold'))
        style.configure('Subtitle.TLabel',
                       background=self.COLORS['bg_primary'],
                       foreground=self.COLORS['text_secondary'],
                       font=('Arial', 10))
        style.configure('Header.TLabel',
                       background=self.COLORS['bg_secondary'],
                       foreground=self.COLORS['text_primary'],
                       font=('Arial', 11, 'bold'))
        style.configure('Info.TLabel',
                       background=self.COLORS['bg_secondary'],
                       foreground=self.COLORS['text_secondary'],
                       font=('Arial', 9))
        
        # Configure button styles
        style.configure('Red.TButton',
                       background=self.COLORS['red_delete'],
                       foreground=self.COLORS['text_light'],
                       font=('Arial', 10, 'bold'))
        style.map('Red.TButton',
                 background=[('active', self.COLORS['red_delete_hover'])])
        
        style.configure('Green.TButton',
                       background=self.COLORS['green_success'],
                       foreground=self.COLORS['text_light'],
                       font=('Arial', 10, 'bold'))
        style.map('Green.TButton',
                 background=[('active', self.COLORS['green_success_hover'])])
        
        style.configure('Blue.TButton',
                       background=self.COLORS['blue_primary'],
                       foreground=self.COLORS['text_light'],
                       font=('Arial', 10))
        style.map('Blue.TButton',
                 background=[('active', self.COLORS['blue_secondary'])])
        
        # Configure Treeview styles
        style.configure('Package.Treeview',
                       background=self.COLORS['bg_secondary'],
                       foreground=self.COLORS['text_primary'],
                       fieldbackground=self.COLORS['bg_secondary'],
                       font=('Arial', 10))
        style.configure('Package.Treeview.Heading',
                       background=self.COLORS['bg_frame'],
                       foreground=self.COLORS['text_primary'],
                       font=('Arial', 10, 'bold'))
        style.map('Package.Treeview',
                 background=[('selected', self.COLORS['blue_primary'])])
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, style='Primary.TFrame')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title section
        self.create_title_section(main_frame)
        
        # Search section with icon
        self.create_search_section(main_frame)
        
        # Main content (split view)
        content_frame = ttk.Frame(main_frame, style='Primary.TFrame')
        content_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        # Left side - Package list
        left_frame = ttk.Frame(content_frame, style='Secondary.TFrame')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        self.create_package_list(left_frame)
        
        # Right side - Package details
        right_frame = ttk.Frame(content_frame, style='Secondary.TFrame')
        right_frame.pack(side='right', fill='both', expand=True, padx=(5, 0))
        
        self.create_package_details(right_frame)
        
        # Progress section
        self.create_progress_section(main_frame)
        
        # Bottom buttons
        self.create_bottom_buttons(main_frame)
    
    def create_title_section(self, parent):
        """Create title and description section"""
        title_frame = ttk.Frame(parent, style='Primary.TFrame')
        title_frame.pack(fill='x', pady=(0, 10))
        
        # Main title
        title_label = ttk.Label(
            title_frame,
            text="🗑️ Linux Application Uninstaller",
            style='Title.TLabel'
        )
        title_label.pack(side='left')
        
        # Subtitle
        subtitle_label = ttk.Label(
            title_frame,
            text="Hapus aplikasi dan bersihkan sisa file di Linux",
            style='Subtitle.TLabel'
        )
        subtitle_label.pack(side='left', padx=(15, 0))
        
        # Status label
        self.status_label = ttk.Label(
            title_frame,
            text="Siap",
            style='Info.TLabel'
        )
        self.status_label.pack(side='right')
    
    def create_search_section(self, parent):
        """Create search section with magnifying glass icon"""
        search_frame = ttk.Frame(parent, style='Secondary.TFrame')
        search_frame.pack(fill='x', pady=(0, 10))
        
        # Search label
        ttk.Label(
            search_frame,
            text="🔍",
            font=('Arial', 14),
            background=self.COLORS['bg_secondary']
        ).pack(side='left', padx=(10, 5))
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_changed)
        
        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=('Arial', 12),
            fg=self.COLORS['text_secondary'],
            bd=1,
            relief='flat',
            bg=self.COLORS['bg_secondary']
        )
        self.search_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.search_entry.insert(0, "Cari aplikasi...")
        self.search_entry.bind('<FocusIn>', self.on_search_focus_in)
        self.search_entry.bind('<FocusOut>', self.on_search_focus_out)
        
        # Search button with icon
        search_btn = tk.Button(
            search_frame,
            text="🔎 Cari",
            font=('Arial', 11, 'bold'),
            bg=self.COLORS['blue_primary'],
            fg=self.COLORS['text_light'],
            bd=0,
            padx=15,
            pady=5,
            command=self.perform_search,
            cursor='hand2'
        )
        search_btn.pack(side='left', padx=(0, 10))
        
        # Clear button
        clear_btn = tk.Button(
            search_frame,
            text="✖ Hapus",
            font=('Arial', 11),
            bg=self.COLORS['bg_frame'],
            fg=self.COLORS['text_primary'],
            bd=0,
            padx=15,
            pady=5,
            command=self.clear_search,
            cursor='hand2'
        )
        clear_btn.pack(side='left')
        
        # Package count
        self.package_count_label = ttk.Label(
            search_frame,
            text="0 paket",
            style='Info.TLabel'
        )
        self.package_count_label.pack(side='right', padx=15)
    
    def create_package_list(self, parent):
        """Create package list Treeview"""
        # Frame with border
        list_frame = tk.Frame(parent, bg=self.COLORS['bg_frame'], bd=1, relief='solid')
        list_frame.pack(fill='both', expand=True)
        
        # Title
        ttk.Label(
            list_frame,
            text="📦 Daftar Aplikasi Terinstall",
            style='Header.TLabel',
            padding=(10, 5)
        ).pack(anchor='w')
        
        # Treeview with scrollbar
        tree_frame = ttk.Frame(list_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        columns = ('name', 'version', 'size', 'section')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            style='Package.Treeview',
            selectmode='browse'
        )
        
        # Configure columns
        self.tree.heading('name', text='Nama Aplikasi')
        self.tree.heading('version', text='Versi')
        self.tree.heading('size', text='Ukuran')
        self.tree.heading('section', text='Kategori')
        
        self.tree.column('name', width=200)
        self.tree.column('version', width=100)
        self.tree.column('size', width=80)
        self.tree.column('section', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind selection event
        self.tree.bind('<<TreeviewSelect>>', self.on_package_selected)
        self.tree.bind('<Double-1>', self.on_package_double_click)
    
    def create_package_details(self, parent):
        """Create package details panel"""
        # Frame with border
        details_frame = tk.Frame(parent, bg=self.COLORS['bg_frame'], bd=1, relief='solid')
        details_frame.pack(fill='both', expand=True)
        
        # Title
        ttk.Label(
            details_frame,
            text="ℹ️ Detail Aplikasi",
            style='Header.TLabel',
            padding=(10, 5)
        ).pack(anchor='w')
        
        # Details content
        self.details_content = tk.Frame(details_frame, bg=self.COLORS['bg_secondary'])
        self.details_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Placeholder text
        self.details_placeholder = ttk.Label(
            self.details_content,
            text="Pilih aplikasi dari daftar untuk melihat detail",
            style='Info.TLabel',
            anchor='center'
        )
        self.details_placeholder.place(relx=0.5, rely=0.5, anchor='center')
        
        # Details will be populated when package is selected
        self.details_labels = {}
    
    def create_progress_section(self, parent):
        """Create progress bar section"""
        progress_frame = ttk.Frame(parent, style='Primary.TFrame')
        progress_frame.pack(fill='x', pady=(10, 0))
        
        # Progress label
        self.progress_label = ttk.Label(
            progress_frame,
            text="",
            style='Info.TLabel'
        )
        self.progress_label.pack(anchor='w')
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=100
        )
        self.progress_bar.pack(fill='x', pady=(5, 0))
        self.progress_bar.pack_forget()  # Hide initially
    
    def create_bottom_buttons(self, parent):
        """Create bottom action buttons"""
        button_frame = ttk.Frame(parent, style='Primary.TFrame')
        button_frame.pack(fill='x', pady=(10, 0))
        
        # Left side - Action buttons
        action_frame = ttk.Frame(button_frame, style='Primary.TFrame')
        action_frame.pack(side='left')
        
        # 🔴 RED DELETE BUTTON - Remove only
        self.remove_btn = tk.Button(
            action_frame,
            text="🗑️ Hapus Aplikasi",
            font=('Arial', 12, 'bold'),
            bg=self.COLORS['red_delete'],
            fg=self.COLORS['text_light'],
            bd=0,
            padx=20,
            pady=10,
            command=self.remove_package,
            state='disabled',
            cursor='hand2'
        )
        self.remove_btn.pack(side='left', padx=(0, 10))
        
        # 🟠 PURGE BUTTON - Remove + Clean residuals
        self.purge_btn = tk.Button(
            action_frame,
            text="🔥 Hapus + Bersihkan",
            font=('Arial', 12, 'bold'),
            bg=self.COLORS['orange_warning'],
            fg=self.COLORS['text_light'],
            bd=0,
            padx=20,
            pady=10,
            command=self.purge_package,
            state='disabled',
            cursor='hand2'
        )
        self.purge_btn.pack(side='left', padx=(0, 10))
        
        # Right side - Info and refresh
        info_frame = ttk.Frame(button_frame, style='Primary.TFrame')
        info_frame.pack(side='right')
        
        # Space info
        self.space_label = ttk.Label(
            info_frame,
            text="Sisa ruang: -",
            style='Info.TLabel'
        )
        self.space_label.pack(side='right', padx=15)
        
        # Refresh button
        refresh_btn = tk.Button(
            info_frame,
            text="🔄 Refresh",
            font=('Arial', 11),
            bg=self.COLORS['bg_frame'],
            fg=self.COLORS['text_primary'],
            bd=0,
            padx=15,
            pady=8,
            command=self.load_packages,
            cursor='hand2'
        )
        refresh_btn.pack(side='right')
    
    # ==================== Event Handlers ====================
    
    def on_search_focus_in(self, event):
        """Handle search entry focus in"""
        if self.search_var.get() == "Cari aplikasi...":
            self.search_entry.delete(0, 'end')
            self.search_entry.config(fg=self.COLORS['text_primary'])
    
    def on_search_focus_out(self, event):
        """Handle search entry focus out"""
        if not self.search_var.get():
            self.search_entry.insert(0, "Cari aplikasi...")
            self.search_entry.config(fg=self.COLORS['text_secondary'])
    
    def on_search_changed(self, *args):
        """Handle search text changes - live filtering"""
        self.filter_packages()
    
    def perform_search(self):
        """Perform search and focus on results"""
        query = self.search_var.get()
        if query and query != "Cari aplikasi...":
            self.filter_packages()
            if self.filtered_packages:
                # Select first match
                self.tree.selection_set(self.tree.get_children()[0])
                self.tree.focus(self.tree.get_children()[0])
    
    def clear_search(self):
        """Clear search and show all packages"""
        self.search_var.set("Cari aplikasi...")
        self.search_entry.config(fg=self.COLORS['text_secondary'])
        self.filter_packages()
    
    def on_package_selected(self, event):
        """Handle package selection"""
        selected = self.tree.selection()
        if selected:
            index = self.tree.index(selected[0])
            if index < len(self.filtered_packages):
                self.selected_package = self.filtered_packages[index]
                self.show_package_details(self.selected_package)
                self.update_button_states()
    
    def on_package_double_click(self, event):
        """Handle double click - quick remove"""
        if self.selected_package:
            self.confirm_and_remove(purge=False)
    
    # ==================== Data Loading ====================
    
    def load_packages(self):
        """Load all installed packages in a separate thread"""
        self.set_loading(True)
        self.update_status("Memuat daftar aplikasi...")
        
        thread = threading.Thread(target=self._load_packages_thread)
        thread.daemon = True
        thread.start()
    
    def _load_packages_thread(self):
        """Thread function to load packages"""
        try:
            self.all_packages = self.package_manager.get_installed_packages()
            self.filtered_packages = self.all_packages.copy()
            
            self.root.after(0, self._on_packages_loaded)
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Gagal memuat paket: {str(e)}"))
            self.root.after(0, lambda: self.set_loading(False))
    
    def _on_packages_loaded(self):
        """Called when packages are loaded"""
        self.populate_package_list()
        self.update_package_count()
        self.set_loading(False)
        self.update_status(f"Siap - {len(self.all_packages)} aplikasi terinstall")
        self.update_space_info()
    
    def filter_packages(self):
        """Filter packages based on search query"""
        query = self.search_var.get().lower()
        
        if not query or query == "cari aplikasi...":
            self.filtered_packages = self.all_packages.copy()
        else:
            self.filtered_packages = [
                pkg for pkg in self.all_packages
                if (query in pkg.name.lower() or 
                    query in pkg.description.lower() or
                    query in pkg.section.lower())
            ]
        
        self.populate_package_list()
        self.update_package_count()
    
    def populate_package_list(self):
        """Populate the Treeview with packages"""
        # Clear current items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add packages
        for pkg in self.filtered_packages:
            size_str = self.file_cleaner.format_size(pkg.size * 1024) if pkg.size else "N/A"
            self.tree.insert('', 'end', values=(
                pkg.name,
                pkg.version[:20] if pkg.version else "-",
                size_str,
                pkg.section
            ))
    
    def update_package_count(self):
        """Update package count label"""
        total = len(self.all_packages)
        shown = len(self.filtered_packages)
        
        if shown == total:
            self.package_count_label.config(text=f"{total} paket")
        else:
            self.package_count_label.config(text=f"{shown} dari {total} paket")
    
    def update_button_states(self):
        """Enable/disable action buttons based on selection"""
        has_selection = self.selected_package is not None
        
        self.remove_btn.config(state='normal' if has_selection else 'disabled')
        self.purge_btn.config(state='normal' if has_selection else 'disabled')
    
    # ==================== Package Details ====================
    
    def show_package_details(self, package: PackageInfo):
        """Show detailed information about a package"""
        # Clear previous details
        for widget in self.details_content.winfo_children():
            widget.destroy()
        
        self.details_placeholder = None
        
        # Create scrollable frame
        canvas = tk.Canvas(self.details_content, bg=self.COLORS['bg_secondary'])
        scrollbar = ttk.Scrollbar(self.details_content, orient='vertical', command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='Secondary.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Add details
        self.add_detail_row(scrollable_frame, "📦 Nama:", package.name)
        self.add_detail_row(scrollable_frame, "📝 Deskripsi:", package.description[:100] + "..." if len(package.description) > 100 else package.description)
        self.add_detail_row(scrollable_frame, "🔢 Versi:", package.version)
        self.add_detail_row(scrollable_frame, "📊 Ukuran:", self.file_cleaner.format_size(package.size * 1024) if package.size else "N/A")
        self.add_detail_row(scrollable_frame, "📁 Kategori:", package.section)
        self.add_detail_row(scrollable_frame, "🏷️ Prioritas:", package.priority)
        self.add_detail_row(scrollable_frame, "👤 Maintainer:", package.maintainer)
        
        # Check if system critical
        if self.package_manager.is_system_critical(package.name):
            warning = tk.Label(
                scrollable_frame,
                text="⚠️ PERINGATAN: Ini adalah paket sistem penting!",
                bg=self.COLORS['orange_warning'],
                fg=self.COLORS['text_light'],
                font=('Arial', 10, 'bold'),
                padx=10,
                pady=5
            )
            warning.pack(fill='x', pady=(10, 0))
        
        # Check for residual files
        residual_size = self.file_cleaner.get_total_residual_size(package.name)
        if residual_size > 0:
            residual_label = tk.Label(
                scrollable_frame,
                text=f"🧹 Sisa file: {self.file_cleaner.format_size(residual_size)}",
                bg=self.COLORS['bg_secondary'],
                fg=self.COLORS['green_success'],
                font=('Arial', 10),
                pady=5
            )
            residual_label.pack(anchor='w', pady=(10, 0))
    
    def add_detail_row(self, parent, label_text, value_text):
        """Add a label-value row to details"""
        row = ttk.Frame(parent, style='Secondary.TFrame')
        row.pack(fill='x', pady=2)
        
        label = ttk.Label(
            row,
            text=label_text,
            style='Info.TLabel',
            width=15,
            anchor='e'
        )
        label.pack(side='left', padx=(0, 10))
        
        value = tk.Label(
            row,
            text=value_text,
            bg=self.COLORS['bg_secondary'],
            fg=self.COLORS['text_primary'],
            font=('Arial', 10),
            anchor='w',
            wraplength=300
        )
        value.pack(side='left', fill='x', expand=True)
    
    # ==================== Package Removal ====================
    
    def remove_package(self):
        """Remove selected package without cleaning residuals"""
        if self.selected_package:
            self.confirm_and_remove(purge=False)
    
    def purge_package(self):
        """Remove selected package and clean residuals"""
        if self.selected_package:
            self.confirm_and_remove(purge=True)
    
    def confirm_and_remove(self, purge: bool):
        """
        Show confirmation dialog and remove package
        
        Args:
            purge: If True, also clean residual files
        """
        package = self.selected_package
        action = "Hapus + Bersihkan" if purge else "Hapus"
        
        # Get residual files info
        residual_files = self.file_cleaner.find_all_residual_files(package.name)
        total_files = sum(len(files) for files in residual_files.values())
        residual_size = self.file_cleaner.get_total_residual_size(package.name)
        
        # Build confirmation message
        msg = f"Apakah Anda yakin ingin {action.lower()} aplikasi berikut?\n\n"
        msg += f"📦 {package.name}\n"
        msg += f"📝 {package.description[:50]}...\n"
        msg += f"📊 Ukuran: {self.file_cleaner.format_size(package.size * 1024)}\n"
        
        if purge and total_files > 0:
            msg += f"\n🧹 File sisa yang akan dihapus: {total_files} ({self.file_cleaner.format_size(residual_size)})"
        
        if self.package_manager.is_system_critical(package.name):
            msg += "\n\n⚠️ PERINGATAN: Ini adalah paket sistem penting!\nPenghapusan dapat mempengaruhi stabilitas sistem."
        
        msg += "\n\nTindakan ini tidak dapat dibatalkan!"
        
        # Show confirmation dialog
        if purge:
            confirm = messagebox.askyesno(
                f"Konfirmasi {action}",
                msg,
                icon=messagebox.WARNING
            )
        else:
            confirm = messagebox.askyesno(
                f"Konfirmasi {action}",
                msg,
                icon=messagebox.WARNING
            )
        
        if confirm:
            self._remove_package_thread(package, purge)
    
    def _remove_package_thread(self, package: PackageInfo, purge: bool):
        """
        Remove package in a separate thread
        
        Args:
            package: Package to remove
            purge: Whether to also clean residuals
        """
        self.set_loading(True)
        self.update_progress(f"Menghapus {package.name}...", 0)
        
        try:
            # Step 1: Remove package
            success, message = self.package_manager.remove_package(package.name, purge=purge)
            
            if not success:
                self.root.after(0, lambda: self.show_error(message))
                self.root.after(0, lambda: self.set_loading(False))
                self.root.after(0, lambda: self.hide_progress())
                return
            
            self.root.after(0, lambda: self.update_progress("Paket dihapus, membersihkan file...", 50))
            
            # Step 2: Clean residuals if purge
            if purge:
                success, message, files_removed = self.file_cleaner.clean_package_residuals(
                    package.name,
                    clean_config=True,
                    clean_cache=True,
                    clean_logs=True,
                    clean_user_data=True
                )
            
            self.root.after(0, lambda: self.update_progress("Selesai!", 100))
            
            # Step 3: Show success message
            self.root.after(0, lambda: self.show_success(
                f"✅ {package.name} berhasil dihapus!\n\n"
                f"Paket telah dihapus dari sistem dan "
                f"{'file residual telah dibersihkan' if purge else 'konfigurasi dipertahankan'}."
            ))
            
            # Step 4: Refresh list - AUTO REMOVE FROM LIST
            self.root.after(0, self.load_packages)
            
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Terjadi kesalahan: {str(e)}"))
            self.root.after(0, lambda: self.set_loading(False))
            self.root.after(0, lambda: self.hide_progress())
    
    # ==================== Utility Methods ====================
    
    def set_loading(self, loading: bool):
        """Set loading state"""
        self.is_loading = loading
        self.root.config(cursor='watch' if loading else '')
        self.root.update()
    
    def update_status(self, message: str):
        """Update status label"""
        self.status_label.config(text=message)
    
    def update_progress(self, message: str, value: int):
        """Update progress bar"""
        self.progress_label.config(text=message)
        self.progress_bar.pack(fill='x', pady=(5, 0))
        self.progress_bar['value'] = value
        self.root.update()
    
    def hide_progress(self):
        """Hide progress bar"""
        self.progress_bar.pack_forget()
        self.progress_label.config(text="")
    
    def update_space_info(self):
        """Update disk space information"""
        try:
            stat = os.statvfs('/')
            free_space = stat.f_bavail * stat.f_frsize
            self.space_label.config(
                text=f"Sisa ruang: {self.file_cleaner.format_size(free_space)}"
            )
        except:
            self.space_label.config(text="Sisa ruang: N/A")
    
    def show_error(self, message: str):
        """Show error message box"""
        messagebox.showerror("❌ Error", message)
        self.set_loading(False)
        self.hide_progress()
    
    def show_success(self, message: str):
        """Show success message box"""
        messagebox.showinfo("✅ Berhasil", message)
        self.set_loading(False)
        self.hide_progress()


def main():
    """Main entry point"""
    root = tk.Tk()
    
    # Set app icon (using emoji as text icon)
    root.tk.call('wm', 'iconphoto', root._w, tk.PhotoImage(data=''))
    
    # Create and run app
    app = AppUninstallerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

