import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from openpyxl import Workbook
import json
import os

# ---------------- User Management ----------------
USER_FILE = "users.json"

def load_users():
    """Load users from file"""
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            return json.load(f)
    else:
        # Default admin user
        return {"admin": "123", "user": "123456"}

def save_users(users):
    """Save users to file"""
    with open(USER_FILE, 'w') as f:
        json.dump(users, f)

def change_password(username):
    """Change password for a user"""
    users = load_users()
    
    # Create password change dialog
    dialog = tk.Toplevel()
    dialog.title("Change Password")
    dialog.geometry("350x200")
    dialog.configure(bg="#f0f8ff")
    dialog.transient(dialog)
    dialog.grab_set()
    
    # Center dialog
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - 175
    y = (dialog.winfo_screenheight() // 2) - 100
    dialog.geometry(f"350x200+{x}+{y}")
    
    tk.Label(dialog, text="Change Password", font=("Arial", 14, "bold"), bg="#f0f8ff").pack(pady=10)
    
    tk.Label(dialog, text="Current Password:", bg="#f0f8ff").pack()
    current_entry = tk.Entry(dialog, show="*")
    current_entry.pack(pady=5)
    
    tk.Label(dialog, text="New Password:", bg="#f0f8ff").pack()
    new_entry = tk.Entry(dialog, show="*")
    new_entry.pack(pady=5)
    
    tk.Label(dialog, text="Confirm Password:", bg="#f0f8ff").pack()
    confirm_entry = tk.Entry(dialog, show="*")
    confirm_entry.pack(pady=5)
    
    def save_password():
        current = current_entry.get()
        new = new_entry.get()
        confirm = confirm_entry.get()
        
        if current != users.get(username, ""):
            messagebox.showerror("Error", "Current password is incorrect!")
            return
        if new != confirm:
            messagebox.showerror("Error", "New passwords do not match!")
            return
        if len(new) < 1:
            messagebox.showerror("Error", "Password cannot be empty!")
            return
        
        users[username] = new
        save_users(users)
        messagebox.showinfo("Success", "Password changed successfully!")
        dialog.destroy()
    
    btn_frame = tk.Frame(dialog, bg="#f0f8ff")
    btn_frame.pack(pady=10)
    
    tk.Button(btn_frame, text="Save", command=save_password, width=10, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(btn_frame, text="Cancel", command=dialog.destroy, width=10, bg="#F44336", fg="white").pack(side=tk.LEFT, padx=5)

def manage_users(parent):
    """Manage users - add/remove users"""
    users = load_users()
    
    dialog = tk.Toplevel(parent)
    dialog.title("User Management")
    dialog.geometry("400x350")
    dialog.configure(bg="#f0f8ff")
    dialog.transient(parent)
    dialog.grab_set()
    
    # Center dialog
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - 200
    y = (dialog.winfo_screenheight() // 2) - 175
    dialog.geometry(f"400x350+{x}+{y}")
    
    tk.Label(dialog, text="User Management", font=("Arial", 14, "bold"), bg="#f0f8ff").pack(pady=10)
    
    # User list frame
    list_frame = tk.Frame(dialog, bg="#f0f8ff")
    list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    
    tk.Label(list_frame, text="Current Users:", bg="#f0f8ff").pack(anchor="w")
    
    users_listbox = tk.Listbox(list_frame)
    users_listbox.pack(fill=tk.BOTH, expand=True)
    
    for user in users.keys():
        users_listbox.insert(tk.END, user)
    
    # Add user frame
    add_frame = tk.Frame(dialog, bg="#f0f8ff")
    add_frame.pack(pady=5)
    
    tk.Label(add_frame, text="New Username:", bg="#f0f8ff").grid(row=0, column=0, padx=5)
    new_user_entry = tk.Entry(add_frame)
    new_user_entry.grid(row=0, column=1, padx=5)
    
    tk.Label(add_frame, text="Password:", bg="#f0f8ff").grid(row=1, column=0, padx=5, pady=5)
    new_pass_entry = tk.Entry(add_frame, show="*")
    new_pass_entry.grid(row=1, column=1, padx=5, pady=5)
    
    def add_user():
        username = new_user_entry.get().strip()
        password = new_pass_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Username and password cannot be empty!")
            return
        if username in users:
            messagebox.showerror("Error", "Username already exists!")
            return
        
        users[username] = password
        save_users(users)
        users_listbox.insert(tk.END, username)
        new_user_entry.delete(0, tk.END)
        new_pass_entry.delete(0, tk.END)
        messagebox.showinfo("Success", f"User '{username}' added successfully!")
    
    def delete_user():
        selected = users_listbox.curselection()
        if not selected:
            messagebox.showwarning("Select User", "Please select a user to delete")
            return
        
        username = users_listbox.get(selected[0])
        
        if username == "admin":
            messagebox.showerror("Error", "Cannot delete admin user!")
            return
        
        confirm = messagebox.askyesno("Confirm", f"Delete user '{username}'?")
        if confirm:
            del users[username]
            save_users(users)
            users_listbox.delete(selected[0])
            messagebox.showinfo("Success", f"User '{username}' deleted!")
    
    tk.Button(add_frame, text="Add User", command=add_user, bg="#4CAF50", fg="white").grid(row=2, column=0, padx=5, pady=5)
    tk.Button(add_frame, text="Delete User", command=delete_user, bg="#F44336", fg="white").grid(row=2, column=1, padx=5, pady=5)
    
    tk.Button(dialog, text="Close", command=dialog.destroy, width=15).pack(pady=10)

# ---------------- Asset Form Window Class ----------------
class AssetFormWindow:
    """A reusable modal form window for adding/editing assets"""
    def __init__(self, parent, title, columns, initial_values=None):
        self.parent = parent
        self.columns = columns
        self.initial_values = initial_values if initial_values else [''] * len(columns)
        self.result = None
        
        # Create modal window
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("700x500")
        self.window.configure(bg="#f0f8ff")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Center window on screen
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (350)
        y = (self.window.winfo_screenheight() // 2) - (250)
        self.window.geometry(f"700x500+{x}+{y}")
        
        # Make window resizable
        self.window.resizable(True, True)
        
        self._create_form()
        
        # Wait for window to close
        self.window.wait_window()
    
    def _create_form(self):
        """Create the form layout with all fields"""
        # Title
        title_label = tk.Label(self.window, text="Asset Details", 
                              font=("Arial", 14, "bold"), bg="#f0f8ff")
        title_label.pack(pady=10)
        
        # Create main frame with scrollbar
        main_frame = tk.Frame(self.window, bg="#f0f8ff")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Canvas and scrollbar for scrolling
        canvas = tk.Canvas(main_frame, bg="#f0f8ff")
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#f0f8ff")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Create entry fields in a grid layout (2 columns)
        self.entries = {}
        
        # Create a frame for the form fields
        form_frame = tk.Frame(scrollable_frame, bg="#f0f8ff")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Group columns into pairs for 2-column layout
        for idx, col in enumerate(self.columns):
            row = idx // 2
            col_pos = idx % 2
            
            # Create field frame
            field_frame = tk.Frame(form_frame, bg="#f0f8ff")
            field_frame.grid(row=row, column=col_pos, padx=10, pady=5, sticky="w")
            
            # Label
            label = tk.Label(field_frame, text=col + ":", 
                           font=("Arial", 10), bg="#f0f8ff", width=15, anchor="w")
            label.pack(side=tk.LEFT)
            
            # Entry field
            entry = tk.Entry(field_frame, font=("Arial", 10), width=25)
            entry.pack(side=tk.LEFT, padx=5)
            
            # Set initial value if editing
            if idx < len(self.initial_values):
                entry.insert(0, self.initial_values[idx])
            
            self.entries[col] = entry
        
        # Button frame
        btn_frame = tk.Frame(self.window, bg="#f0f8ff")
        btn_frame.pack(pady=15)
        
        # Save button
        save_btn = tk.Button(btn_frame, text="Save Asset", command=self._save,
                            width=15, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        save_btn.pack(side=tk.LEFT, padx=10)
        
        # Cancel button
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=self._cancel,
                              width=15, bg="#F44336", fg="white", font=("Arial", 10, "bold"))
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Bind Enter key to save
        self.window.bind('<Return>', lambda e: self._save())
        # Bind Escape key to cancel
        self.window.bind('<Escape>', lambda e: self._cancel())
        
        # Focus on first entry
        if self.columns:
            self.entries[self.columns[0]].focus()
    
    def _save(self):
        """Save the form data"""
        values = []
        for col in self.columns:
            value = self.entries[col].get().strip()
            values.append(value)
        
        # Check if any field has data
        if not any(values):
            messagebox.showwarning("Validation", "Please fill in at least one field", parent=self.window)
            return
        
        self.result = values
        self.window.destroy()
    
    def _cancel(self):
        """Cancel and close the form"""
        self.result = None
        self.window.destroy()

# Initialize global current_user variable
current_user = None

# ---------------- Splash Screen ----------------
def splash_screen():
    splash = tk.Tk()
    splash.title("Saraswat Asset List")
    splash.geometry("400x200")
    splash.configure(bg="#e6f2ff")
    
    # Center splash screen
    splash.update_idletasks()
    x = (splash.winfo_screenwidth() // 2) - 200
    y = (splash.winfo_screenheight() // 2) - 100
    splash.geometry(f"400x200+{x}+{y}")
    
    tk.Label(splash, text="Welcome to Saraswat Assets", font=("Arial", 16, "bold"), bg="#e6f2ff").pack(expand=True)
    splash.after(2000, lambda: [splash.destroy(), login_page()])
    splash.mainloop()

# ---------------- Login Page ----------------
def login_page():
    # Store current logged in user globally
    global current_user
    
    def check_login():
        username = username_entry.get().strip()
        password = password_entry.get()
        users = load_users()
        
        if username in users and users[username] == password:
            current_user = username
            root.destroy()
            home_page()
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password")

    global root
    root = tk.Tk()
    root.title("Login - Saraswat Asset List")
    root.geometry("400x250")
    root.configure(bg="#f0f8ff")
    
    # Center login window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - 200
    y = (root.winfo_screenheight() // 2) - 125
    root.geometry(f"400x250+{x}+{y}")

    tk.Label(root, text="Username:", font=("Arial", 12), bg="#f0f8ff").pack(pady=5)
    username_entry = tk.Entry(root)
    username_entry.pack(pady=5)

    tk.Label(root, text="Password:", font=("Arial", 12), bg="#f0f8ff").pack(pady=5)
    password_entry = tk.Entry(root, show="*")
    password_entry.pack(pady=5)
    
    # Bind Enter key to login
    password_entry.bind('<Return>', lambda e: check_login())

    tk.Button(root, text="Login", command=check_login, width=15, bg="#3399ff", fg="white").pack(pady=20)
    root.mainloop()

# ---------------- Home Page ----------------
def home_page():
    home = tk.Tk()
    home.title("Home - Saraswat Asset List")
    home.geometry("1200x650")
    home.configure(bg="#e6f2ff")

    # Welcome Label
    tk.Label(home, text="Welcome to Saraswat Assets List", font=("Arial", 18, "bold"), bg="#e6f2ff").pack(pady=10)

    # Hamburger Menu
    def open_menu():
        menu = tk.Toplevel()
        menu.title("Menu Options")
        menu.geometry("220x180")
        menu.configure(bg="#f0f8ff")
        menu.transient(home)
        
        # Center menu
        menu.update_idletasks()
        x = home.winfo_x() + (home.winfo_width() // 2) - 110
        y = home.winfo_y() + 50
        menu.geometry(f"220x180+{x}+{y}")
        
        # Display current user
        tk.Label(menu, text=f"User: {current_user}", font=("Arial", 10, "bold"), bg="#f0f8ff").pack(pady=5)
        
        tk.Button(menu, text="Change Password", width=20, command=lambda: change_password(current_user)).pack(pady=5)
        
        # Only admin can manage users
        if current_user == "admin":
            tk.Button(menu, text="User Management", width=20, command=lambda: manage_users(home)).pack(pady=5)
        
        tk.Button(menu, text="Logout", width=20, command=lambda: logout()).pack(pady=5)
    
    def logout():
        menu.destroy()
        home.destroy()
        login_page()

    menu_button = tk.Button(home, text="\u2630", font=("Arial", 18), command=open_menu)
    menu_button.place(x=1150, y=10)

    # ---------------- Buttons Frame ----------------
    btn_frame = tk.Frame(home, bg="#e6f2ff")
    btn_frame.pack(pady=5)

    # ---------------- Asset Table ----------------
    columns = ["CODE","BRANCH/DEPT","LOCATION","AMC VENDOR","Asset Type","HOST NAME","IP ADDRESS",
               "SERIAL NUMBER","QR CODE","MONITOR S/N","MONITOR QR CODE","Latest OS","C DRIVE SPACE","DLP",
               "ANTI VIRUS","DSM","BIGFIX","KLASSIFY","TRELLEX Laptop","SYSTEM STATUS",
               "SCANNER/PRINTER QR CODE","SCANNER/PRINTER SERIAL NUMBER",
               "UPS MAKE/MODEL","UPS SERIAL NUMBER","UPS QR","UPS BATTERY QUANTITY","REMARKS"]

    table_frame = tk.Frame(home)
    table_frame.pack(pady=10, fill=tk.BOTH, expand=True)

    tree = ttk.Treeview(table_frame, columns=columns, show='headings')
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100, anchor='center')

    vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.pack(side='right', fill='y')
    hsb.pack(side='bottom', fill='x')
    tree.pack(fill=tk.BOTH, expand=True)

    # ---------------- Button Functions ----------------
    def add_asset():
        """Open form to add new asset"""
        form = AssetFormWindow(home, "Add New Asset", columns)
        if form.result:
            tree.insert('', tk.END, values=form.result)
            messagebox.showinfo("Success", "Asset added successfully!")

    def edit_asset():
        """Open form to edit selected asset"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Edit Asset", "Please select a row to edit")
            return
        
        old_values = tree.item(selected[0])['values']
        # Convert tuple to list and ensure we have values for all columns
        old_values_list = list(old_values)
        while len(old_values_list) < len(columns):
            old_values_list.append('')
        
        form = AssetFormWindow(home, "Edit Asset", columns, old_values_list)
        if form.result:
            tree.item(selected[0], values=form.result)
            messagebox.showinfo("Success", "Asset updated successfully!")

    def delete_asset():
        """Delete selected asset"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Delete Asset", "Please select a row to delete")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this asset?")
        if confirm:
            tree.delete(selected[0])
            messagebox.showinfo("Success", "Asset deleted successfully!")

    def export_excel():
        """Export data to Excel file"""
        wb = Workbook()
        ws = wb.active
        ws.append(columns)
        for row_id in tree.get_children():
            ws.append(tree.item(row_id)['values'])
        file_name = "Saraswat_Assets.xlsx"
        wb.save(file_name)
        messagebox.showinfo("Export", f"Data exported successfully to {file_name}")

    # ---------------- Buttons ----------------
    tk.Button(btn_frame, text="Add Asset", command=add_asset, width=15, bg="#4CAF50", fg="white").pack(side='left', padx=5)
    tk.Button(btn_frame, text="Edit Asset", command=edit_asset, width=15, bg="#FFC107").pack(side='left', padx=5)
    tk.Button(btn_frame, text="Delete Asset", command=delete_asset, width=15, bg="#F44336", fg="white").pack(side='left', padx=5)
    tk.Button(btn_frame, text="Export to Excel", command=export_excel, width=15, bg="#2196F3", fg="white").pack(side='left', padx=5)

    home.mainloop()

# ---------------- Start App ----------------
if __name__ == "__main__":
    splash_screen()
