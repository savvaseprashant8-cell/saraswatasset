import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.checkbox import CheckBox
from kivy.uix.spinner import Spinner
from kivy.properties import ObjectProperty
from kivy.core.window import Window
import json
import os

# Set window size for desktop testing (will auto-adjust on mobile)
Window.size = (360, 640)

# ---------------- User Management ----------------
USER_FILE = "users.json"

def load_users():
    """Load users from file"""
    if os.path.exists(USER_FILE):
        with open(USER_FILE, 'r') as f:
            return json.load(f)
    else:
        return {"admin": "123", "user": "123456"}

def save_users(users):
    """Save users to file"""
    with open(USER_FILE, 'w') as f:
        json.dump(users, f)

# Global variable for current user
current_user = None

# Asset columns
columns = ["CODE", "BRANCH/DEPT", "LOCATION", "AMC VENDOR", "Asset Type", "HOST NAME", "IP ADDRESS",
           "SERIAL NUMBER", "QR CODE", "MONITOR S/N", "MONITOR QR CODE", "Latest OS", "C DRIVE SPACE", "DLP",
           "ANTI VIRUS", "DSM", "BIGFIX", "KLASSIFY", "TRELLEX Laptop", "SYSTEM STATUS",
           "SCANNER/PRINTER QR CODE", "SCANNER/PRINTER SERIAL NUMBER",
           "UPS MAKE/MODEL", "UPS SERIAL NUMBER", "UPS QR", "UPS BATTERY QUANTITY", "REMARKS"]

# Store assets in memory
assets = []

# ---------------- Splash Screen ----------------
class SplashScreen(Screen):
    def on_enter(self):
        from kivy.clock import Clock
        Clock.schedule_once(self.switch_to_login, 2)
    
    def switch_to_login(self, dt):
        self.manager.current = 'login'

# ---------------- Login Screen ----------------
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super(LoginScreen, self).__init__(**kwargs)
    
    def check_login(self, username, password):
        global current_user
        users = load_users()
        
        if username in users and users[username] == password:
            current_user = username
            self.manager.current = 'home'
        else:
            self.show_error("Login Failed", "Incorrect username or password")
    
    def show_error(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_label(text=message, size_hint_y=None, height=40)
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()

# ---------------- Home Screen ----------------
class HomeScreen(Screen):
    pass

# ---------------- Asset Form Screen ----------------
class AssetFormScreen(Screen):
    def __init__(self, mode='add', edit_data=None, **kwargs):
        super(AssetFormScreen, self).__init__(**kwargs)
        self.mode = mode
        self.edit_data = edit_data if edit_data else [''] * len(columns)
    
    def on_enter(self):
        layout = self.ids.form_layout
        layout.clear_widgets()
        
        # Title
        title_text = "Add New Asset" if self.mode == 'add' else "Edit Asset"
        self.ids.title_label.text = title_text
        
        # Create scrollable form
        scroll = ScrollView(size_hint=(1, 0.85))
        form_grid = GridLayout(cols=2, size_hint_y=None, padding=10, spacing=10)
        form_grid.bind(minimum_height=form_grid.setter('height'))
        
        self.inputs = {}
        
        for idx, col in enumerate(columns):
            # Label
            lbl = Label(text=col + ":", size_hint_y=None, height=40, size_hint_x=0.4)
            form_grid.add_widget(lbl)
            
            # Input field
            if col == "SYSTEM STATUS":
                # Dropdown for system status
                spinner = Spinner(
                    text=self.edit_data[idx] if idx < len(self.edit_data) else 'WORKING',
                    values=('WORKING', 'NOT WORKING', 'KEPT ASIDE'),
                    size_hint_y=None,
                    height=40,
                    size_hint_x=0.6
                )
                self.inputs[col] = spinner
                form_grid.add_widget(spinner)
            else:
                txt = TextInput(
                    text=self.edit_data[idx] if idx < len(self.edit_data) else '',
                    multiline=False,
                    size_hint_y=None,
                    height=40,
                    size_hint_x=0.6
                )
                self.inputs[col] = txt
                form_grid.add_widget(txt)
        
        scroll.add_widget(form_grid)
        layout.add_widget(scroll)
    
    def save_asset(self):
        values = []
        for col in columns:
            if col == "SYSTEM STATUS":
                values.append(self.inputs[col].text)
            else:
                values.append(self.inputs[col].text.strip())
        
        if not any(values):
            self.show_error("Validation", "Please fill in at least one field")
            return
        
        if self.mode == 'add':
            assets.append(values)
        else:
            # Find and update the asset
            for i, asset in enumerate(assets):
                if asset == self.edit_data:
                    assets[i] = values
                    break
        
        self.show_success("Success", "Asset saved successfully!")
    
    def show_error(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_success(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=self.on_success)
        popup.open()
    
    def on_success(self, instance):
        self.manager.current = 'home'

# ---------------- Change Password Screen ----------------
class ChangePasswordScreen(Screen):
    def change_password(self, current_pass, new_pass, confirm_pass):
        global current_user
        users = load_users()
        
        if current_pass != users.get(current_user, ""):
            self.show_error("Error", "Current password is incorrect!")
            return
        if new_pass != confirm_pass:
            self.show_error("Error", "New passwords do not match!")
            return
        if len(new_pass) < 1:
            self.show_error("Error", "Password cannot be empty!")
            return
        
        users[current_user] = new_pass
        save_users(users)
        self.show_success("Success", "Password changed successfully!")
    
    def show_error(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_success(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=self.go_back)
        popup.open()
    
    def go_back(self, instance):
        self.manager.current = 'home'

# ---------------- User Management Screen ----------------
class UserManagementScreen(Screen):
    def on_enter(self):
        self.refresh_users()
    
    def refresh_users(self):
        users = load_users()
        self.ids.user_list.text = "\n".join([f"• {u}" for u in users.keys()])
    
    def add_user(self, username, password):
        users = load_users()
        
        if not username or not password:
            self.show_error("Error", "Username and password cannot be empty!")
            return
        if username in users:
            self.show_error("Error", "Username already exists!")
            return
        
        users[username] = password
        save_users(users)
        self.refresh_users()
        self.ids.new_username.text = ''
        self.ids.new_password.text = ''
        self.show_success("Success", f"User '{username}' added!")
    
    def delete_user(self, username):
        users = load_users()
        
        if username == "admin":
            self.show_error("Error", "Cannot delete admin user!")
            return
        
        if username in users:
            del users[username]
            save_users(users)
            self.refresh_users()
            self.show_success("Success", f"User '{username}' deleted!")
    
    def show_error(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_success(self, title, message):
        box = BoxLayout(orientation='vertical', padding=20, spacing=10)
        box.add_widget(Label(text=message, size_hint_y=None, height=40))
        btn = Button(text='OK', size_hint_y=None, height=40)
        box.add_widget(btn)
        popup = Popup(title=title, content=box, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()

# ---------------- Menu Screen ----------------
class MenuScreen(Screen):
    def on_enter(self):
        self.ids.user_label.text = f"User: {current_user}"
        if current_user != "admin":
            self.ids.user_mgmt_btn.disabled = True
            self.ids.user_mgmt_btn.opacity = 0.5

# ---------------- Main App ----------------
class SaraswatAssetApp(App):
    def build(self):
        sm = ScreenManager()
        
        sm.add_widget(SplashScreen(name='splash'))
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(AssetFormScreen(name='asset_form'))
        sm.add_widget(ChangePasswordScreen(name='change_password'))
        sm.add_widget(UserManagementScreen(name='user_management'))
        
        return sm

if __name__ == '__main__':
    SaraswatAssetApp().run()
