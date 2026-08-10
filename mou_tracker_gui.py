#!/usr/bin/env python3
"""
MOU Tracker - Board of Apprenticeship Training (Northern Region)
Official Government-Themed UI using Local boat-logo.png (Absolute Path Fix)
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog, Toplevel, ttk
import sqlite3
from datetime import datetime
import pandas as pd
from tkcalendar import Calendar 
from PIL import Image
import os

# Appearance Settings (Matching BOAT Official Theme Colors)
ctk.set_appearance_mode("light")  
ctk.set_default_color_theme("blue")  

DB_NAME = "mou_database.db"

# ==================== SMART ABSOLUTE LOGO PATH FINDER ====================
# Yeh script ke exact folder me logo files ko dhoondega (No relative path issue)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_NAMES = ["boat-logo.png", "boat_logo.png", "logo.png", "BOAT-logo.png"]
LOGO_PATH = None

for name in LOGO_NAMES:
    test_path = os.path.join(SCRIPT_DIR, name)
    if os.path.exists(test_path):
        LOGO_PATH = test_path
        break

# ==================== DATABASE INITIALIZATION ====================
def init_database():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS universities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            university_name TEXT NOT NULL,
            university_type TEXT,
            sign_date TEXT,
            expiry_date TEXT,
            duration_months INTEGER,
            status TEXT DEFAULT 'Active',
            regional_office TEXT,
            nodal_officer_name TEXT,
            nodal_officer_phone TEXT,
            nodal_officer_email TEXT,
            bot_nodal_officer TEXT,
            agreement_copy TEXT,
            renewal_status TEXT DEFAULT 'Not Due',
            remarks TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# ==================== DATE PARSING HELPER ====================
def clean_and_format_date(date_val):
    if pd.isna(date_val) or str(date_val).strip() == "":
        return ""
    
    if isinstance(date_val, datetime) or hasattr(date_val, 'strftime'):
        return date_val.strftime("%d-%m-%Y")
        
    date_str = str(date_val).strip()
    
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%b-%Y", "%d %b %Y"):
        try:
            return datetime.strptime(date_str, fmt).strftime("%d-%m-%Y")
        except ValueError:
            continue
            
    try:
        dt = pd.to_datetime(date_val)
        if not pd.isna(dt):
            return dt.strftime("%d-%m-%Y")
    except:
        pass
        
    return date_str

def calculate_status(expiry_date_str):
    try:
        clean_date = clean_and_format_date(expiry_date_str)
        expiry = datetime.strptime(clean_date, "%d-%m-%Y")
        today = datetime.now()
        days_left = (expiry - today).days
        if days_left < 0:
            return "Expired"
        elif days_left <= 30:
            return "Expiring"
        else:
            return "Active"
    except:
        return "Unknown"

def calculate_days_remaining(expiry_date_str):
    try:
        clean_date = clean_and_format_date(expiry_date_str)
        expiry = datetime.strptime(clean_date, "%d-%m-%Y")
        today = datetime.now()
        return (expiry - today).days
    except:
        return 0

def get_status_color(status):
    colors = {
        "Active": "#10B981",    
        "Expiring": "#F59E0B",   
        "Expired": "#EF4444",    
        "Renewed": "#3B82F6"     
    }
    return colors.get(status, "#6B7280")

def get_all_mous():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM universities ORDER BY expiry_date')
    data = cursor.fetchall()
    conn.close()
    return data

def save_mou(data, mou_id=None):
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
    try:
        data['sign_date'] = clean_and_format_date(data['sign_date'])
        data['expiry_date'] = clean_and_format_date(data['expiry_date'])
        status = calculate_status(data['expiry_date'])
        data['status'] = status
        
        if mou_id:
            cursor.execute('''
                UPDATE universities SET
                    university_name = ?, university_type = ?, sign_date = ?,
                    expiry_date = ?, duration_months = ?, status = ?,
                    regional_office = ?, nodal_officer_name = ?, nodal_officer_phone = ?,
                    nodal_officer_email = ?, bot_nodal_officer = ?, agreement_copy = ?,
                    renewal_status = ?, remarks = ?
                WHERE id = ?
            ''', (
                data['university_name'], data['university_type'], data['sign_date'],
                data['expiry_date'], data['duration_months'], data['status'],
                data['regional_office'], data['nodal_officer_name'], data['nodal_officer_phone'],
                data['nodal_officer_email'], data['bot_nodal_officer'], data['agreement_copy'],
                data['renewal_status'], data['remarks'], mou_id
            ))
        else:
            cursor.execute('''
                INSERT INTO universities (
                    university_name, university_type, sign_date, expiry_date,
                    duration_months, status, regional_office, nodal_officer_name,
                    nodal_officer_phone, nodal_officer_email, bot_nodal_officer,
                    agreement_copy, renewal_status, remarks
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['university_name'], data['university_type'], data['sign_date'],
                data['expiry_date'], data['duration_months'], data['status'],
                data['regional_office'], data['nodal_officer_name'], data['nodal_officer_phone'],
                data['nodal_officer_email'], data['bot_nodal_officer'], data['agreement_copy'],
                data['renewal_status'], data['remarks']
            ))
        conn.commit()
    finally:
        conn.close()

def delete_mou(mou_id):
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM universities WHERE id = ?', (mou_id,))
        conn.commit()
    finally:
        conn.close()

def get_stats():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM universities")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM universities WHERE status = 'Active'")
        active = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM universities WHERE status = 'Expiring'")
        expiring = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM universities WHERE status = 'Expired'")
        expired = cursor.fetchone()[0]
    finally:
        conn.close()
    return {"total": total, "active": active, "expiring": expiring, "expired": expired}

# ==================== MAIN APPLICATION CLASS ====================
class MOUTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("BOAT (Northern Region) - HEIs MOU Tracker Portal")
        self.geometry("1400x850")
        self.minsize(1220, 750)
        
        init_database()
        
        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)
        
        self.setup_grid_styles()
        
        self.create_sidebar()
        
        self.right_container = ctk.CTkFrame(self, fg_color="#F8FAFC", corner_radius=0)
        self.right_container.grid(row=0, column=1, sticky="nsew")
        self.right_container.grid_columnconfigure(0, weight=1)
        
        self.right_container.grid_rowconfigure(0, weight=0) # Header Row
        self.right_container.grid_rowconfigure(1, weight=1) # Main Work Area Row
        self.right_container.grid_rowconfigure(2, weight=0) # Statusbar Row
        
        self.create_header()
        self.create_work_area()
        self.create_statusbar()
        
        self.current_filter = "All"
        self.show_dashboard()

    def setup_grid_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview",
                        background="#FFFFFF",
                        foreground="#1E293B",
                        rowheight=38,
                        fieldbackground="#FFFFFF",
                        font=("Segoe UI", 11))
        
        self.style.map("Treeview", 
                  background=[('selected', '#0F172A')], # Navy Blue select background
                  foreground=[('selected', '#FFFFFF')])
                  
        self.style.configure("Treeview.Heading",
                        background="#F1F5F9",
                        foreground="#0F172A",
                        relief="flat",
                        font=("Segoe UI", 11, "bold"))
        self.style.map("Treeview.Heading",
                  background=[('active', '#E2E8F0')])

    # ==================== SIDEBAR ====================
    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color="#0F172A") 
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(11, weight=1)
        
        side_logo_lbl = ctk.CTkLabel(
            self.sidebar, 
            text="🎓  MOU PORTAL",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        side_logo_lbl.grid(row=0, column=0, padx=20, pady=(35, 2), sticky="w")
        
        side_sub = ctk.CTkLabel(
            self.sidebar,
            text="BOAT Northern Region",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#64748B"
        )
        side_sub.grid(row=1, column=0, padx=20, pady=(0, 30), sticky="w")
        
        nav_items = [
            ("📊", "Dashboard", lambda: self.set_filter("All")),
            ("📋", "All MOUs List", lambda: self.set_filter("All")),
            ("⚠️", "Expiring Soon", lambda: self.set_filter("Expiring")),
            ("✅", "Renewed MOUs", lambda: self.set_filter("Renewed")),
            ("➕", "Add New MOU", self.show_add_form),
        ]
        
        for i, (icon, text, command) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}   {text}",
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="normal"),
                fg_color="transparent",
                text_color="#94A3B8",
                hover_color="#1E293B",
                anchor="w",
                height=42,
                corner_radius=8,
                command=command
            )
            btn.grid(row=i, column=0, padx=12, pady=3, sticky="ew")
            
        div = ctk.CTkFrame(self.sidebar, height=1, fg_color="#1E293B")
        div.grid(row=7, column=0, padx=15, pady=15, sticky="ew")
        
        import_excel_btn = ctk.CTkButton(
            self.sidebar,
            text="📥  Import from Excel",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            height=40,
            corner_radius=8,
            fg_color="#3B82F6", 
            hover_color="#2563EB",
            command=self.import_from_excel
        )
        import_excel_btn.grid(row=8, column=0, padx=12, pady=5, sticky="ew")
        
        export_excel_btn = ctk.CTkButton(
            self.sidebar,
            text="📤  Export to Excel",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            height=40,
            corner_radius=8,
            fg_color="#10B981", 
            hover_color="#059669",
            command=self.export_to_excel
        )
        export_excel_btn.grid(row=9, column=0, padx=12, pady=5, sticky="ew")
        
        self.theme_switch = ctk.CTkSwitch(
            self.sidebar, 
            text="Dark UI Mode",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#94A3B8",
            progress_color="#3B82F6",
            command=self.toggle_theme
        )
        self.theme_switch.grid(row=11, column=0, padx=20, pady=20, sticky="s")

    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("dark")
            self.style.configure("Treeview", background="#1E293B", foreground="#E2E8F0", fieldbackground="#1E293B")
            self.style.configure("Treeview.Heading", background="#0F172A", foreground="#FFFFFF")
            self.right_container.configure(fg_color="#0F172A")
            self.status_label.configure(text_color="#94A3B8")
        else:
            ctk.set_appearance_mode("light")
            self.style.configure("Treeview", background="#FFFFFF", foreground="#1E293B", fieldbackground="#FFFFFF")
            self.style.configure("Treeview.Heading", background="#F1F5F9", foreground="#0F172A")
            self.right_container.configure(fg_color="#F8FAFC")
            self.status_label.configure(text_color="#475569")

    # ==================== NEW OFFICIAL GOVERNMENT HEADER ====================
    def create_header(self):
        # Header Container
        self.header = ctk.CTkFrame(self.right_container, height=90, corner_radius=0, fg_color=["#FFFFFF", "#0F172A"], border_width=1, border_color=["#E5E7EB", "#1E293B"])
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)
        self.header.grid_columnconfigure(1, weight=1) # Title area expands
        
        # Column 0: BOAT NR Logo Loading Frame (Using absolute path for boat-logo.png)
        logo_frame = ctk.CTkFrame(self.header, width=70, height=70, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=(15, 10), pady=10, sticky="w")
        logo_frame.grid_propagate(False)
        
        has_logo = False
        if LOGO_PATH and os.path.exists(LOGO_PATH):
            try:
                # PIL open cleanly
                img = Image.open(LOGO_PATH)
                
                # CustomTkinter CTkImage uses modern vector canvas rendering (No garbage collection bug!)
                logo_img = ctk.CTkImage(light_image=img, dark_image=img, size=(60, 60))
                
                logo_lbl = ctk.CTkLabel(logo_frame, image=logo_img, text="")
                logo_lbl.pack(fill="both", expand=True)
                has_logo = True
            except Exception as e:
                print(f"Error loading logo: {e}")
                
        if not has_logo:
            # Fallback classic vector badge inside logo frame
            badge_lbl = ctk.CTkLabel(logo_frame, text="🏛", font=ctk.CTkFont(size=38), text_color="#1E3A8A")
            badge_lbl.pack(fill="both", expand=True, pady=10)

        # Column 1: Ministry and Office Official Title
        title_text_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        title_text_frame.grid(row=0, column=1, padx=5, pady=10, sticky="w")
        
        office_name_lbl = ctk.CTkLabel(
            title_text_frame,
            text="BOARD OF APPRENTICESHIP TRAINING (NORTHERN REGION)",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=["#1E3A8A", "#60A5FA"] # Royal Slate Blue (Official Govt color)
        )
        office_name_lbl.grid(row=0, column=0, sticky="w")
        
        ministry_sub_lbl = ctk.CTkLabel(
            title_text_frame,
            text="An Autonomous Body under Ministry of Education, Government of India",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=["#475569", "#94A3B8"]
        )
        ministry_sub_lbl.grid(row=1, column=0, sticky="w", pady=(2, 0))
        
        # Column 2: Search Entry (Right Side of Header)
        search_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        search_frame.grid(row=0, column=2, padx=10, pady=10, sticky="e")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search HEIs...",
            width=220,
            height=34,
            corner_radius=6,
            fg_color=["#F3F4F6", "#1E293B"],
            border_color=["#D1D5DB", "#334155"],
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.search_entry.pack(side="left", padx=10)
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_university())
        
        # Date & Calendar Badge on Extreme Right
        today_label = ctk.CTkLabel(
            search_frame,
            text=f"📅 {datetime.now().strftime('%d-%b-%Y')}",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color=["#475569", "#94A3B8"]
        )
        today_label.pack(side="right", padx=10)
        
        # 🇮🇳 Indian National Flag Tricolor Ribbon (Beautiful Touch!)
        flag_ribbon = ctk.CTkFrame(self.right_container, height=4, corner_radius=0)
        flag_ribbon.grid(row=0, column=0, sticky="esw") # Placed exactly below the Header Frame
        flag_ribbon.grid_columnconfigure((0, 1, 2), weight=1)
        
        orange_bar = ctk.CTkFrame(flag_ribbon, fg_color="#F97316", height=4, corner_radius=0)
        orange_bar.grid(row=0, column=0, sticky="ew")
        
        white_bar = ctk.CTkFrame(flag_ribbon, fg_color="#FFFFFF", height=4, corner_radius=0)
        white_bar.grid(row=0, column=1, sticky="ew")
        
        green_bar = ctk.CTkFrame(flag_ribbon, fg_color="#10B981", height=4, corner_radius=0)
        green_bar.grid(row=0, column=2, sticky="ew")

    def create_work_area(self):
        self.work_area = ctk.CTkFrame(self.right_container, corner_radius=0, fg_color="transparent")
        self.work_area.grid(row=1, column=0, sticky="nsew")
        self.work_area.grid_columnconfigure(0, weight=1)
        self.work_area.grid_rowconfigure(2, weight=1) 

    def create_statusbar(self):
        self.statusbar = ctk.CTkFrame(self.right_container, height=28, corner_radius=0, fg_color=["#F1F5F9", "#0F172A"], border_width=1, border_color=["#E2E8F0", "#1E293B"])
        self.statusbar.grid(row=2, column=0, sticky="ew")
        self.statusbar.grid_propagate(False)
        
        self.status_label = ctk.CTkLabel(
            self.statusbar,
            text="🟢 BOAT NR Database Hub Online | System Fail-Safe Protected",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=["#475569", "#94A3B8"]
        )
        self.status_label.grid(row=0, column=0, padx=15, pady=2, sticky="w")

    def clear_work_area(self):
        for widget in self.work_area.winfo_children():
            widget.destroy()

    def set_filter(self, category):
        self.current_filter = category
        self.show_dashboard()

    # ==================== VIEW 1: DASHBOARD ====================
    def show_dashboard(self):
        self.clear_work_area()
        
        stats = get_stats()
        
        # Stats Metric Tiles
        stats_frame = ctk.CTkFrame(self.work_area, fg_color="transparent")
        stats_frame.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="ew")
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.create_metric_card(stats_frame, 0, "📋", "Total Partnerships", stats['total'], "#2563EB")
        self.create_metric_card(stats_frame, 1, "🟢", "Active MOUs", stats['active'], "#10B981")
        self.create_metric_card(stats_frame, 2, "🟡", "Expiring (30 Days)", stats['expiring'], "#F59E0B")
        self.create_metric_card(stats_frame, 3, "🔴", "Expired MOUs", stats['expired'], "#EF4444")
        
        # Action Toolbar (Glassmorphism look)
        toolbar = ctk.CTkFrame(self.work_area, fg_color=["#FFFFFF", "#1E293B"], height=52, corner_radius=10, border_width=1, border_color=["#E2E8F0", "#334155"])
        toolbar.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        toolbar.grid_propagate(False)
        
        add_btn = ctk.CTkButton(toolbar, text="➕ Add New MOU", width=120, height=34, corner_radius=8, command=lambda: self.show_add_form(), fg_color="#3B82F6", hover_color="#2563EB")
        add_btn.grid(row=0, column=0, padx=15, pady=8)
        
        edit_btn = ctk.CTkButton(toolbar, text="✏️ Edit Selected", width=130, height=34, corner_radius=8, command=self.edit_selected, fg_color=["#F1F5F9", "#334155"], text_color=["#0F172A", "#E2E8F0"], hover_color=["#E2E8F0", "#475569"])
        edit_btn.grid(row=0, column=1, padx=5, pady=8)
        
        renew_btn = ctk.CTkButton(toolbar, text="🔄 Renew Selected", width=140, height=34, corner_radius=8, command=self.renew_selected, fg_color="#F59E0B", hover_color="#D97706")
        renew_btn.grid(row=0, column=2, padx=5, pady=8)
        
        delete_btn = ctk.CTkButton(toolbar, text="🗑️ Delete Selected", width=130, height=34, corner_radius=8, command=self.delete_selected, fg_color="#EF4444", hover_color="#DC2626")
        delete_btn.grid(row=0, column=3, padx=5, pady=8)
        
        # Grid Treeview Container
        table_container = ctk.CTkFrame(self.work_area, fg_color=["#FFFFFF", "#1E293B"], corner_radius=12, border_width=1, border_color=["#E2E8F0", "#334155"])
        table_container.grid(row=2, column=0, padx=15, pady=(5, 15), sticky="nsew")
        self.work_area.grid_rowconfigure(2, weight=1)
        
        table_container.grid_columnconfigure(0, weight=1)
        table_container.grid_rowconfigure(0, weight=1)
        
        all_data = []
        if self.current_filter == "All":
            all_data = get_all_mous()
        elif self.current_filter == "Expiring":
            all_data = [m for m in get_all_mous() if calculate_days_remaining(m[4]) <= 30]
        elif self.current_filter == "Renewed":
            conn = sqlite3.connect(DB_NAME, timeout=30)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT * FROM universities WHERE renewal_status = 'Renewed' ORDER BY expiry_date")
                all_data = cursor.fetchall()
            finally:
                conn.close()
                
        self.render_mou_treeview(table_container, all_data)

    def create_metric_card(self, parent, col, emoji, title, value, accent_color):
        card = ctk.CTkFrame(parent, fg_color=["#FFFFFF", "#1E293B"], corner_radius=12, border_width=1, border_color=["#E2E8F0", "#334155"], height=85)
        card.grid(row=0, column=col, padx=5, pady=5, sticky="ew")
        card.grid_propagate(False)
        card.grid_columnconfigure(1, weight=1)
        
        em_lbl = ctk.CTkLabel(card, text=emoji, font=ctk.CTkFont(size=26))
        em_lbl.grid(row=0, column=0, rowspan=2, padx=(15, 10), pady=12)
        
        val_lbl = ctk.CTkLabel(card, text=str(value), font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"), text_color=accent_color)
        val_lbl.grid(row=0, column=1, padx=5, pady=(10, 0), sticky="w")
        
        sub_lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(family="Segoe UI", size=12, weight="normal"), text_color=["#64748B", "#94A3B8"])
        sub_lbl.grid(row=1, column=1, padx=5, pady=(0, 10), sticky="w")

    # ==================== TREEVIEW DATA RENDERING MODULE ====================
    def render_mou_treeview(self, container, data_list):
        cols = ("ID", "Name", "Type", "Sign Date", "Expiry Date", "Days Left", "Status", "Nodal Contacts")
        self.tree = ttk.Treeview(container, columns=cols, show="headings", selectmode="browse")
        
        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        col_widths = {"ID": 45, "Name": 300, "Type": 120, "Sign Date": 95, "Expiry Date": 95, "Days Left": 110, "Status": 90, "Nodal Contacts": 200}
        for col in cols:
            self.tree.heading(col, text=col, anchor="w")
            self.tree.column(col, width=col_widths.get(col, 100), minwidth=50, stretch=True if col in ("Name", "Nodal Contacts") else False)
            
        # Color coding configuration
        self.tree.tag_configure("Active", foreground="#059669") 
        self.tree.tag_configure("Expiring", foreground="#D97706") 
        self.tree.tag_configure("Expired", foreground="#DC2626") 
        
        # Zebra striping tags configuration
        self.tree.tag_configure("oddrow", background="#FFFFFF" if self.theme_switch.get() == 0 else "#1E293B")
        self.tree.tag_configure("evenrow", background="#F8FAFC" if self.theme_switch.get() == 0 else "#111827")
        
        for index, row in enumerate(data_list):
            mou_id = row[0]
            name = row[1]
            utype = row[2] or "N/A"
            sign_dt = row[3] or "N/A"
            exp_dt = row[4] or "N/A"
            status = calculate_status(exp_dt)
            days = calculate_days_remaining(exp_dt)
            
            day_str = f"Expired ({abs(days)}d ago)" if days < 0 else f"{days} days"
            contact_str = f"{row[8] or ''} - {row[9] or ''}".strip(" - ") or "N/A"
            
            status_map = {"Active": "🟢 Active", "Expiring": "🟡 Expiring", "Expired": "🔴 Expired"}
            status_text = status_map.get(status, f"⚪ {status}")
            
            row_tag = "evenrow" if index % 2 == 0 else "oddrow"
            
            item_id = self.tree.insert("", "end", values=(mou_id, name, utype, sign_dt, exp_dt, day_str, status_text, contact_str), tags=(status, row_tag))
            
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

    # ==================== TOOLBAR BUTTON COMMANDS ====================
    def get_selected_id(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Required", "Kripya list me se pehle kisi University par click karke select karein!")
            return None
        return self.tree.item(selected_item)['values'][0]

    def edit_selected(self):
        m_id = self.get_selected_id()
        if m_id:
            self.show_add_form(m_id)

    def renew_selected(self):
        m_id = self.get_selected_id()
        if m_id:
            self.quick_renew_popup(m_id)

    def delete_selected(self):
        m_id = self.get_selected_id()
        if m_id:
            self.confirm_delete(m_id)

    # ==================== SEARCH BAR FUNCTIONALITY ====================
    def search_university(self):
        keyword = self.search_entry.get().strip().lower()
        all_data = get_all_mous()
        
        if not keyword:
            self.show_dashboard()
            return
            
        matched_data = [m for m in all_data if keyword in m[1].lower()]
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for index, row in enumerate(matched_data):
            mou_id = row[0]
            name = row[1]
            utype = row[2] or "N/A"
            sign_dt = row[3] or "N/A"
            exp_dt = row[4] or "N/A"
            status = calculate_status(exp_dt)
            days = calculate_days_remaining(exp_dt)
            day_str = f"Expired ({abs(days)}d ago)" if days < 0 else f"{days} days"
            contact_str = f"{row[8] or ''} - {row[9] or ''}".strip(" - ") or "N/A"
            
            status_map = {"Active": "🟢 Active", "Expiring": "🟡 Expiring", "Expired": "🔴 Expired"}
            status_text = status_map.get(status, f"⚪ {status}")
            
            row_tag = "evenrow" if index % 2 == 0 else "oddrow"
            item_id = self.tree.insert("", "end", values=(mou_id, name, utype, sign_dt, exp_dt, day_str, status_text, contact_str), tags=(status, row_tag))

    # ==================== CALENDAR POPUP POPULATOR 📅 ====================
    def open_calendar_popup(self, entry_widget):
        popup = Toplevel(self)
        popup.title("Select Date")
        popup.geometry("300x320")
        popup.resizable(False, False)
        popup.grab_set() 
        
        cal = Calendar(popup, selectmode='day', date_pattern='dd-mm-yyyy')
        cal.pack(pady=15, fill="both", expand=True)
        
        def set_date():
            selected_date = cal.get_date()
            entry_widget.delete(0, "end")
            entry_widget.insert(0, selected_date)
            popup.destroy()
            
        select_btn = ctk.CTkButton(popup, text="Select", width=120, height=35, corner_radius=6, command=set_date)
        select_btn.pack(pady=10)

    # ==================== 🔄 RENEW MOU QUICK POPUP WINDOW (FAIL-SAFE) 🔄 ====================
    def quick_renew_popup(self, mou_id):
        conn = sqlite3.connect(DB_NAME, timeout=30)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        uni_name = ""
        try:
            cursor.execute("SELECT university_name FROM universities WHERE id = ?", (mou_id,))
            row = cursor.fetchone()
            if row:
                uni_name = row['university_name']
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {str(e)}")
            return
        finally:
            conn.close()

        renew_window = Toplevel(self)
        renew_window.title("MOU Renewal Portal 🔄")
        renew_window.geometry("500x350")
        renew_window.resizable(False, False)
        renew_window.grab_set()

        bg_frame = ctk.CTkFrame(renew_window, fg_color=["#F8FAFC", "#1E293B"], corner_radius=12)
        bg_frame.pack(fill="both", expand=True, padx=15, pady=15)

        title_lbl = ctk.CTkLabel(
            bg_frame, 
            text="🔄 MOU Renewal Portal", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=["#1E293B", "#FFFFFF"]
        )
        title_lbl.pack(pady=(15, 5))

        uni_lbl = ctk.CTkLabel(
            bg_frame, 
            text=uni_name, 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=["#475569", "#94A3B8"],
            wraplength=440
        )
        uni_lbl.pack(pady=(0, 15))

        sign_label = ctk.CTkLabel(bg_frame, text="New Start / Sign Date:", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"))
        sign_label.pack(anchor="w", padx=45, pady=(5, 2))

        sign_frame = ctk.CTkFrame(bg_frame, fg_color="transparent")
        sign_frame.pack(fill="x", padx=45, pady=(0, 10))
        sign_frame.grid_columnconfigure(0, weight=1)

        new_sign_entry = ctk.CTkEntry(sign_frame, height=36, corner_radius=6)
        new_sign_entry.grid(row=0, column=0, sticky="ew")
        new_sign_entry.insert(0, datetime.now().strftime("%d-%m-%Y")) 

        sign_cal_btn = ctk.CTkButton(sign_frame, text="📅", width=36, height=36, corner_radius=6, command=lambda: self.open_calendar_popup(new_sign_entry))
        sign_cal_btn.grid(row=0, column=1, padx=(5, 0))

        expiry_label = ctk.CTkLabel(bg_frame, text="New Expiry Date *:", font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"))
        expiry_label.pack(anchor="w", padx=45, pady=(5, 2))

        expiry_frame = ctk.CTkFrame(bg_frame, fg_color="transparent")
        expiry_frame.pack(fill="x", padx=45, pady=(0, 15))
        expiry_frame.grid_columnconfigure(0, weight=1)

        new_expiry_entry = ctk.CTkEntry(expiry_frame, height=36, corner_radius=6, placeholder_text="Click on calendar 📅")
        new_expiry_entry.grid(row=0, column=0, sticky="ew")

        expiry_cal_btn = ctk.CTkButton(expiry_frame, text="📅", width=36, height=36, corner_radius=6, command=lambda: self.open_calendar_popup(new_expiry_entry))
        expiry_cal_btn.grid(row=0, column=1, padx=(5, 0))

        def process_renewal():
            sign_dt_val = new_sign_entry.get().strip()
            exp_dt_val = new_expiry_entry.get().strip()

            if not exp_dt_val:
                messagebox.showerror("Error", "Please select a valid Expiry Date!")
                return

            status_calculated = calculate_status(exp_dt_val)
            
            duration = 0
            try:
                if sign_dt_val and exp_dt_val:
                    d1 = datetime.strptime(sign_dt_val, "%d-%m-%Y")
                    d2 = datetime.strptime(exp_dt_val, "%d-%m-%Y")
                    duration = abs((d2.year - d1.year) * 12 + d2.month - d1.month)
            except:
                duration = 0

            db_conn = sqlite3.connect(DB_NAME, timeout=30)
            db_cursor = db_conn.cursor()
            try:
                db_cursor.execute('''
                    UPDATE universities 
                    SET sign_date = ?, 
                        expiry_date = ?, 
                        duration_months = ?, 
                        status = ?, 
                        renewal_status = 'Renewed',
                        remarks = COALESCE(remarks, '') || ?
                    WHERE id = ?
                ''', (sign_dt_val, exp_dt_val, duration, status_calculated, 
                      f"\n[System Log: Renewed on {datetime.now().strftime('%d-%m-%Y')}]", 
                      mou_id))
                db_conn.commit()
                messagebox.showinfo("Success", "MOU Successfully Renewed! Record moved to 'Renewed' category. 🎉")
                renew_window.destroy()
                self.show_dashboard() 
            except Exception as sql_err:
                messagebox.showerror("SQL Error", f"Failed to write to DB:\n{str(sql_err)}")
            finally:
                db_conn.close()

        btn_frame = ctk.CTkFrame(bg_frame, fg_color="transparent")
        btn_frame.pack(pady=(10, 15))

        cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=100, height=36, fg_color="#94A3B8", hover_color="#64748B", command=renew_window.destroy)
        cancel_btn.grid(row=0, column=0, padx=8)

        confirm_btn = ctk.CTkButton(btn_frame, text="✅ Confirm Renewal", width=150, height=36, fg_color="#10B981", hover_color="#059669", command=process_renewal)
        confirm_btn.grid(row=0, column=1, padx=8)

    # ==================== VIEW 5: ADD / EDIT MOU FORM ====================
    def show_add_form(self, edit_id=None):
        self.page_title.configure(text="➕ Create Partnership Record" if not edit_id else "✏️ Update Partnership Record")
        self.clear_work_area()
        
        existing_data = {
            'name': "", 'type': "", 'sign': "", 'expiry': "",
            'dur': "", 'region': "", 'n_name': "", 'n_phone': "",
            'n_email': "", 'bot_n': "", 'renew_status': "Not Due", 'remarks': ""
        }
        
        if edit_id:
            conn = sqlite3.connect(DB_NAME, timeout=30)
            conn.row_factory = sqlite3.Row 
            cursor = conn.cursor()
            try:
                cursor.execute('SELECT * FROM universities WHERE id = ?', (edit_id,))
                row = cursor.fetchone()
                if row:
                    def get_safe_str(key, default=""):
                        val = row[key]
                        if val is None or pd.isna(val) or str(val).strip().lower() == "nan":
                            return default
                        return str(val).strip()

                    existing_data = {
                        'name': get_safe_str('university_name'),
                        'type': get_safe_str('university_type'),
                        'sign': get_safe_str('sign_date'),
                        'expiry': get_safe_str('expiry_date'),
                        'dur': get_safe_str('duration_months', '0'),
                        'region': get_safe_str('regional_office'),
                        'n_name': get_safe_str('nodal_officer_name'),
                        'n_phone': get_safe_str('nodal_officer_phone'),
                        'n_email': get_safe_str('nodal_officer_email'),
                        'bot_n': get_safe_str('bot_nodal_officer'),
                        'renew_status': get_safe_str('renewal_status', 'Not Due'),
                        'remarks': get_safe_str('remarks')
                    }
            except Exception as e:
                messagebox.showerror("Error", f"Data load karne me dikkat aayi:\n{str(e)}")
            finally:
                conn.close()
                
        try:
            form_panel = ctk.CTkFrame(self.work_area, fg_color=["#FFFFFF", "#1E293B"], corner_radius=12, border_width=1, border_color=["#E2E8F0", "#334155"])
            form_panel.grid(row=0, column=0, padx=15, pady=15, sticky="ew")
            form_panel.grid_columnconfigure((0, 1), weight=1)
            
            sec1 = ctk.CTkLabel(form_panel, text="🏛  Institution Information", font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"), text_color=["#1E293B", "#FFFFFF"])
            sec1.grid(row=0, column=0, columnspan=2, padx=25, pady=(20, 10), sticky="w")
            
            self.f_name = ctk.CTkEntry(form_panel, placeholder_text="University / Institution Name *", height=42, corner_radius=6)
            self.f_name.grid(row=1, column=0, columnspan=2, padx=25, pady=5, sticky="ew")
            self.f_name.insert(0, existing_data['name'])
            
            type_options = ["State University", "Central University", "Private", "Deemed", "IIT/NIT"]
            selected_type = existing_data['type']
            if selected_type and selected_type not in type_options:
                type_options.append(selected_type)
            
            self.f_type = ctk.CTkOptionMenu(form_panel, values=type_options, height=42, corner_radius=6)
            self.f_type.grid(row=2, column=0, padx=(25, 10), pady=5, sticky="ew")
            if selected_type:
                self.f_type.set(selected_type)
            else:
                self.f_type.set("State University")
            
            self.f_region = ctk.CTkEntry(form_panel, placeholder_text="Regional BOAT Office / Location", height=42, corner_radius=6)
            self.f_region.grid(row=2, column=1, padx=(10, 25), pady=5, sticky="ew")
            self.f_region.insert(0, existing_data['region'])
            
            sec2 = ctk.CTkLabel(form_panel, text="📅 Agreement Specifications", font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"), text_color=["#1E293B", "#FFFFFF"])
            sec2.grid(row=3, column=0, columnspan=2, padx=25, pady=(20, 10), sticky="w")
            
            # Sign Date
            sign_date_frame = ctk.CTkFrame(form_panel, fg_color="transparent")
            sign_date_frame.grid(row=4, column=0, padx=(25, 10), pady=5, sticky="ew")
            sign_date_frame.grid_columnconfigure(0, weight=1)
            
            self.f_sign = ctk.CTkEntry(sign_date_frame, placeholder_text="Sign Date (DD-MM-YYYY)", height=42, corner_radius=6)
            self.f_sign.grid(row=0, column=0, sticky="ew")
            self.f_sign.insert(0, existing_data['sign'])
            
            sign_cal_btn = ctk.CTkButton(sign_date_frame, text="📅", width=40, height=42, corner_radius=6, command=lambda: self.open_calendar_popup(self.f_sign))
            sign_cal_btn.grid(row=0, column=1, padx=(5, 0))
            
            # Expiry Date
            expiry_date_frame = ctk.CTkFrame(form_panel, fg_color="transparent")
            expiry_date_frame.grid(row=4, column=1, padx=(10, 25), pady=5, sticky="ew")
            expiry_date_frame.grid_columnconfigure(0, weight=1)
            
            self.f_expiry = ctk.CTkEntry(expiry_date_frame, placeholder_text="Expiry Date (DD-MM-YYYY) *", height=42, corner_radius=6)
            self.f_expiry.grid(row=0, column=0, sticky="ew")
            self.f_expiry.insert(0, existing_data['expiry'])
            
            expiry_cal_btn = ctk.CTkButton(expiry_date_frame, text="📅", width=40, height=42, corner_radius=6, command=lambda: self.open_calendar_popup(self.f_expiry))
            expiry_cal_btn.grid(row=0, column=1, padx=(5, 0))
            
            self.f_dur = ctk.CTkEntry(form_panel, placeholder_text="Duration (Months)", height=42, corner_radius=6)
            self.f_dur.grid(row=5, column=0, padx=(25, 10), pady=5, sticky="ew")
            self.f_dur.insert(0, existing_data['dur'])
            
            renew_options = ["Not Due", "Under Process", "Renewed", "Expired"]
            selected_renew = existing_data['renew_status']
            if selected_renew and selected_renew not in renew_options:
                renew_options.append(selected_renew)
                
            self.f_renew = ctk.CTkOptionMenu(form_panel, values=renew_options, height=42, corner_radius=6)
            self.f_renew.grid(row=5, column=1, padx=(10, 25), pady=5, sticky="ew")
            if selected_renew:
                self.f_renew.set(selected_renew)
            else:
                self.f_renew.set("Not Due")
            
            sec3 = ctk.CTkLabel(form_panel, text="👤 Primary Nodal Contacts", font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"), text_color=["#1E293B", "#FFFFFF"])
            sec3.grid(row=6, column=0, columnspan=2, padx=25, pady=(20, 10), sticky="w")
            
            self.f_n_name = ctk.CTkEntry(form_panel, placeholder_text="University Contact Person Name", height=42, corner_radius=6)
            self.f_n_name.grid(row=7, column=0, padx=(25, 10), pady=5, sticky="ew")
            self.f_n_name.insert(0, existing_data['n_name'])
            
            self.f_n_phone = ctk.CTkEntry(form_panel, placeholder_text="Contact Phone Number", height=42, corner_radius=6)
            self.f_n_phone.grid(row=7, column=1, padx=(10, 25), pady=5, sticky="ew")
            self.f_n_phone.insert(0, existing_data['n_phone'])
            
            self.f_n_email = ctk.CTkEntry(form_panel, placeholder_text="Contact Email Address", height=42, corner_radius=6)
            self.f_n_email.grid(row=8, column=0, padx=(25, 10), pady=5, sticky="ew")
            self.f_n_email.insert(0, existing_data['n_email'])
            
            self.f_bot_n = ctk.CTkEntry(form_panel, placeholder_text="Assigned BOAT Nodal Officer", height=42, corner_radius=6)
            self.f_bot_n.grid(row=8, column=1, padx=(10, 25), pady=5, sticky="ew")
            self.f_bot_n.insert(0, existing_data['bot_n'])
            
            sec4 = ctk.CTkLabel(form_panel, text="📝 Additional Notes", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color="#475569")
            sec4.grid(row=9, column=0, columnspan=2, padx=25, pady=(15, 2), sticky="w")
            
            self.f_remarks = ctk.CTkTextbox(form_panel, height=80, corner_radius=6, border_width=1, border_color="#CBD5E1")
            self.f_remarks.grid(row=10, column=0, columnspan=2, padx=25, pady=(2, 15), sticky="ew")
            self.f_remarks.insert("1.0", existing_data['remarks'])
            
            btn_frame = ctk.CTkFrame(form_panel, fg_color="transparent")
            btn_frame.grid(row=11, column=0, columnspan=2, padx=25, pady=(15, 25))
            
            cancel_btn = ctk.CTkButton(btn_frame, text="Cancel", width=110, height=40, corner_radius=6, fg_color="#94A3B8", hover_color="#64748B", command=self.show_dashboard)
            cancel_btn.grid(row=0, column=0, padx=8)
            
            save_btn = ctk.CTkButton(btn_frame, text="💾 Save Records", width=140, height=40, corner_radius=6, fg_color="#10B981", hover_color="#059669", command=lambda: self.save_form_data(edit_id))
            save_btn.grid(row=0, column=1, padx=8)
            
        except Exception as gui_err:
            messagebox.showerror("UI Error", f"Form draw karne me error aaya:\n{str(gui_err)}")
            self.show_dashboard()

    def save_form_data(self, edit_id=None):
        name = self.f_name.get().strip()
        expiry = self.f_expiry.get().strip()
        
        if not name or not expiry:
            messagebox.showerror("Validation Error", "Please fill in University Name and Expiry Date!")
            return
            
        data = {
            'university_name': name,
            'university_type': self.f_type.get(),
            'sign_date': self.f_sign.get().strip(),
            'expiry_date': expiry,
            'duration_months': self.f_dur.get().strip(),
            'regional_office': self.f_region.get().strip(),
            'nodal_officer_name': self.f_n_name.get().strip(),
            'nodal_officer_phone': self.f_n_phone.get().strip(),
            'nodal_officer_email': self.f_n_email.get().strip(),
            'bot_nodal_officer': self.f_bot_n.get().strip(),
            'agreement_copy': "",
            'renewal_status': self.f_renew.get(),
            'remarks': self.f_remarks.get("1.0", "end").strip()
        }
        
        try:
            data['duration_months'] = int(data['duration_months']) if data['duration_months'] else 0
        except:
            data['duration_months'] = 0
            
        save_mou(data, edit_id)
        messagebox.showinfo("Operation Successful", "Information saved securely.")
        self.show_dashboard()

    def edit_mou(self, edit_id):
        self.show_add_form(edit_id)

    def confirm_delete(self, delete_id):
        ans = messagebox.askyesno("Confirm Operations", "Are you sure you want to delete this entry?")
        if ans:
            delete_mou(delete_id)
            messagebox.showinfo("Success", "Record deleted successfully.")
            self.show_dashboard()

    # ==================== EXCEL IMPORT MODULE ====================
    def import_from_excel(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        if not file_path:
            return
            
        conn = None
        try:
            df = pd.read_excel(file_path)
            
            required_cols = ['Name of the HEIs', 'End Date']
            for col in required_cols:
                if col not in df.columns:
                    messagebox.showerror(
                        "Import Error", 
                        f"Aapki Excel sheet me '{col}' naam ka column nahi mila!\n\n"
                        f"Kripya check karein ki columns ke naam exactly ye hone chahiye."
                    )
                    return
            
            conn = sqlite3.connect(DB_NAME, timeout=30)
            cursor = conn.cursor()
            
            success_count = 0
            for index, row in df.iterrows():
                uni_name = str(row['Name of the HEIs']).strip() if not pd.isna(row['Name of the HEIs']) else ""
                
                if not uni_name or uni_name == "nan":
                    continue
                
                expiry_raw = row['End Date']
                exp_date = clean_and_format_date(expiry_raw)
                status = calculate_status(exp_date)
                
                sign_raw = row.get('Start Date', '')
                sign_date = clean_and_format_date(sign_raw)
                
                uni_type = str(row.get('NAAC or NIRF', '')).strip() if not pd.isna(row.get('NAAC or NIRF')) else ''
                if uni_type == "nan": uni_type = ""
                
                district = str(row.get('District', '')).strip() if not pd.isna(row.get('District')) else ''
                state = str(row.get('State', '')).strip() if not pd.isna(row.get('State')) else ''
                location = f"{district}, {state}".strip(", ")
                if location == "nan": location = ""
                
                nodal_name = str(row.get('AEDP Nodal Officer', '')).strip() if not pd.isna(row.get('AEDP Nodal Officer')) else ''
                if nodal_name == "nan": nodal_name = ""
                
                nodal_phone = str(row.get('Mobile No.', '')).strip() if not pd.isna(row.get('Mobile No.')) else ''
                if nodal_phone == "nan": nodal_phone = ""
                if nodal_phone.endswith(".0"):
                    nodal_phone = nodal_phone[:-2]
                
                nodal_email = str(row.get('Email Id', '')).strip() if not pd.isna(row.get('Email Id')) else ''
                if nodal_email == "nan": nodal_email = ""
                
                mou_signed_status = str(row.get('MoU Signed', '')).strip() if not pd.isna(row.get('MoU Signed')) else ''
                if mou_signed_status == "nan": mou_signed_status = ""
                remarks = f"MOU Status: {mou_signed_status}" if mou_signed_status else ""
                
                duration = 0
                try:
                    if sign_date and exp_date:
                        d1 = datetime.strptime(sign_date, "%d-%m-%Y")
                        d2 = datetime.strptime(exp_date, "%d-%m-%Y")
                        duration = abs((d2.year - d1.year) * 12 + d2.month - d1.month)
                except:
                    duration = 0
                
                cursor.execute('SELECT id FROM universities WHERE university_name = ?', (uni_name,))
                exists = cursor.fetchone()
                
                if exists:
                    cursor.execute('''
                        UPDATE universities SET
                            university_type = ?, sign_date = ?, expiry_date = ?,
                            duration_months = ?, status = ?, regional_office = ?,
                            nodal_officer_name = ?, nodal_officer_phone = ?,
                            nodal_officer_email = ?, remarks = ?
                        WHERE university_name = ?
                    ''', (uni_type, sign_date, exp_date, duration, status, location, 
                          nodal_name, nodal_phone, nodal_email, remarks, uni_name))
                else:
                    cursor.execute('''
                        INSERT INTO universities (
                            university_name, university_type, sign_date, expiry_date,
                            duration_months, status, regional_office, nodal_officer_name,
                            nodal_officer_phone, nodal_officer_email, remarks
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (uni_name, uni_type, sign_date, exp_date, duration, status, location, 
                          nodal_name, nodal_phone, nodal_email, remarks))
                
                success_count += 1
            
            conn.commit()
            messagebox.showinfo("Import Success", f"🎉 Bohat badiya! {success_count} HEIs ka data successfully upload ho gaya hai!")
            self.show_dashboard()
            
        except Exception as e:
            messagebox.showerror("Error", f"Excel sheet read karne me issue aaya:\n{str(e)}")
        finally:
            if conn:
                conn.close()

    # ==================== EXCEL EXPORT MODULE ====================
    def export_to_excel(self):
        mou_list = get_all_mous()
        if not mou_list:
            messagebox.showwarning("System State Exception", "Database empty. Nothing to export.")
            return
            
        target_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"BOAT_MOU_Master_Report_{datetime.now().strftime('%Y%m%d')}"
        )
        
        if target_path:
            columns_schema = [
                "ID", "University Name", "Type", "Sign Date", "Expiry Date", "Duration Months",
                "Status Badge", "BOAT Regional Area", "University Nodal Officer", "Phone", "Email",
                "Assigned BOAT Officer", "Attachment Path", "Process State", "Remarks", "Entry Created"
            ]
            
            df = pd.DataFrame(mou_list, columns=columns_schema)
            df['Remaining Calendar Days'] = df['Expiry Date'].apply(calculate_days_remaining)
            
            with pd.ExcelWriter(target_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Partnerships Summary', index=False)
                
                ws = writer.sheets['Partnerships Summary']
                for col in ws.columns:
                    max_len = max(len(str(cell.value or '')) for cell in col)
                    col_letter = chr(65 + col[0].column - 1) if col[0].column <= 26 else f"A{chr(65 + col[0].column - 27)}"
                    ws.column_dimensions[col_letter].width = min(max_len + 3, 50)
                    
            messagebox.showinfo("Export Successful", f"Excel document generated at:\n{target_path}")

# ==================== MAIN EXECUTION POINT ====================
if __name__ == "__main__":
    app = MOUTrackerApp()
    app.mainloop()