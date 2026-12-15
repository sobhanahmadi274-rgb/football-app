import threading
import time
import requests
import json
import os
from kivy.app import App
from kivy.utils import platform
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.button import MDIconButton, MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivy.core.window import Window
from kivy.uix.image import Image
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.clock import Clock
import urllib3

urllib3.disable_warnings()

# فقط روی کامپیوتر سایز پنجره رو تنظیم کن (روی گوشی تمام‌صفحه میشه)
if platform not in ("android", "ios"):
    Window.size = (400, 750)

SERVER_URL = "https://sobhan010ahmadi010.pythonanywhere.com"


def get_user_file():
    app = App.get_running_app()
    if app:
        return os.path.join(app.user_data_dir, "user_data.json")
    return "user_data.json"


def save_user(phone, name):
    with open(get_user_file(), "w") as f:
        json.dump({"phone": phone, "name": name}, f)


def load_user():
    path = get_user_file()
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return None


current_user = {"phone": "", "name": ""}


class BallBox(MDFloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (0.9, None)
        self.height = 220
        self.pos_hint = {"center_x": 0.5}

        self.box = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height=130,
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            padding=20
        )
        with self.box.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = RoundedRectangle(radius=[15])
            Color(0, 0, 0, 1)
            self.line = Line(width=2)
        self.box.bind(pos=self.update_rect, size=self.update_rect)
        self.add_widget(self.box)

        self.ball_top = Image(source='images/ball.png', size_hint=(None, None), size=(60, 60),
                              pos_hint={"center_x": 0.5, "top": 1})
        self.add_widget(self.ball_top)

        self.ball_bottom = Image(source='images/ball.png', size_hint=(None, None), size=(60, 60),
                                 pos_hint={"center_x": 0.5, "y": 0})
        self.add_widget(self.ball_bottom)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
        self.line.rounded_rectangle = (instance.pos[0], instance.pos[1], instance.size[0], instance.size[1], 15)


class SplashScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Image(source='images/pitch.png', allow_stretch=True, keep_ratio=False))

        layout = MDBoxLayout(orientation='vertical', pos_hint={"center_x": 0.5, "center_y": 0.5},
                             size_hint=(None, None), size=(300, 100))
        self.title_label = MDLabel(
            text="Football App",
            halign="center",
            font_style="H3",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            bold=True
        )
        layout.add_widget(self.title_label)
        self.add_widget(layout)

        threading.Thread(target=self.go_to_next, daemon=True).start()

    def go_to_next(self):
        time.sleep(3)
        user = load_user()
        if user:
            current_user["phone"] = user["phone"]
            current_user["name"] = user["name"]
            Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'main'))
        else:
            Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'login'))


class LoginScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Image(source='images/pitch.png', allow_stretch=True, keep_ratio=False))

        layout = MDBoxLayout(orientation='vertical', pos_hint={"center_x": 0.5, "center_y": 0.5},
                             size_hint=(0.9, None), height=300, spacing=20)

        self.name_input = MDTextField(hint_text="Name", mode="rectangle")
        self.phone_input = MDTextField(hint_text="Phone (09...)", mode="rectangle", input_filter="int")

        btn = MDRaisedButton(text="Register", pos_hint={"center_x": 0.5}, size_hint=(0.5, None), height=50)
        btn.bind(on_release=self.register)

        self.status = MDLabel(text="", halign="center", theme_text_color="Error")

        layout.add_widget(self.name_input)
        layout.add_widget(self.phone_input)
        layout.add_widget(btn)
        layout.add_widget(self.status)
        self.add_widget(layout)

    def register(self, instance):
        self.status.text = "Connecting..."
        name = self.name_input.text
        phone = self.phone_input.text
        threading.Thread(target=self.do_register, args=(name, phone), daemon=True).start()

    def do_register(self, name, phone):
        try:
            res = requests.post(f"{SERVER_URL}/register", json={"name": name, "phone": phone},
                                timeout=30, verify=False)
            data = res.json()
            if "message" in data:
                current_user["phone"] = phone
                current_user["name"] = name
                save_user(phone, name)
                Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'main'))
            elif "error" in data and "already" in data["error"]:
                current_user["phone"] = phone
                current_user["name"] = name
                save_user(phone, name)
                Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'main'))
            else:
                err = data.get("error", "Error")
                Clock.schedule_once(lambda dt: setattr(self.status, 'text', err))
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.status, 'text', str(e)[:60]))


class MainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Image(source='images/pitch.png', allow_stretch=True, keep_ratio=False))

        top_bar = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=50,
                              pos_hint={"top": 1}, padding=[10, 10])
        list_btn = MDIconButton(icon="book-open-variant", theme_icon_color="Custom",
                                icon_color=(1, 1, 1, 1), pos_hint={"center_y": 0.5})
        list_btn.bind(on_release=self.show_members_list)
        top_bar.add_widget(list_btn)
        top_bar.add_widget(MDLabel(text="Ready List", theme_text_color="Custom",
                                   text_color=(1, 1, 1, 1), valign="center"))
        self.add_widget(top_bar)

        self.count_label = MDLabel(
            text="0",
            halign="center",
            font_style="H1",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            bold=True,
            pos_hint={"center_y": 0.55}
        )
        self.add_widget(self.count_label)

        bottom_bar = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=120,
                                 pos_hint={"x": 0, "y": 0.05}, spacing=5, padding=5)

        self.add_bottom_button(bottom_bar, "pencil", "Edit Name", self.show_edit_name)
        self.add_bottom_button(bottom_bar, "phone", "Edit Phone", self.show_edit_phone)
        self.ready_btn = self.add_bottom_button(bottom_bar, "hand-back-right", "I'm Ready", self.mark_ready)
        self.not_ready_btn = self.add_bottom_button(bottom_bar, "hand-back-right-off", "Not Ready",
                                                    self.mark_not_ready, disabled=True)

        self.add_widget(bottom_bar)
        self.is_ready = False

    def on_enter(self):
        self.update_count()

    def update_count(self):
        try:
            res = requests.get(f"{SERVER_URL}/members", timeout=30, verify=False)
            data = res.json()
            members = data.get("members", [])
            ready_count = sum(1 for m in members if m["is_ready"])
            self.count_label.text = str(ready_count)

            for m in members:
                if m["phone"] == current_user["phone"]:
                    self.is_ready = m["is_ready"]
                    break

            self.update_buttons()
        except:
            pass

    def update_buttons(self):
        if self.is_ready:
            self.ready_btn.disabled = True
            self.ready_btn.md_bg_color = (0.8, 0.8, 0.8, 1)
            self.ready_btn.icon_color = (0.5, 0.5, 0.5, 1)
            self.not_ready_btn.disabled = False
            self.not_ready_btn.md_bg_color = (1, 1, 1, 1)
            self.not_ready_btn.icon_color = (0.2, 0.6, 0.2, 1)
        else:
            self.ready_btn.disabled = False
            self.ready_btn.md_bg_color = (1, 1, 1, 1)
            self.ready_btn.icon_color = (0.2, 0.6, 0.2, 1)
            self.not_ready_btn.disabled = True
            self.not_ready_btn.md_bg_color = (0.8, 0.8, 0.8, 1)
            self.not_ready_btn.icon_color = (0.5, 0.5, 0.5, 1)

    def add_bottom_button(self, parent, icon, text, callback, disabled=False):
        box = MDBoxLayout(orientation='vertical')
        btn = MDIconButton(
            icon=icon,
            theme_icon_color="Custom",
            icon_color=(0.2, 0.6, 0.2, 1) if not disabled else (0.5, 0.5, 0.5, 1),
            md_bg_color=(1, 1, 1, 1) if not disabled else (0.8, 0.8, 0.8, 1),
            disabled=disabled,
            icon_size="30sp"
        )
        btn.bind(on_release=callback)
        box.add_widget(btn)
        box.add_widget(MDLabel(text=text, halign="center", theme_text_color="Custom",
                               text_color=(1, 1, 1, 1), font_style="Caption"))
        parent.add_widget(box)
        return btn

    def show_dialog(self, title, hint, callback):
        box = BallBox()
        box.box.add_widget(MDLabel(text=title, halign="center", theme_text_color="Custom",
                                   text_color=(0, 0, 0, 1), bold=True))
        text_input = MDTextField(hint_text=hint, mode="rectangle", line_color_focus=(0, 0, 0, 1),
                                 text_color_focus=(0, 0, 0, 1), text_color_normal=(0, 0, 0, 1),
                                 hint_text_color_normal=(0.5, 0.5, 0.5, 1))
        box.box.add_widget(text_input)
        cancel_btn = MDRaisedButton(text="Cancel", md_bg_color=(0.8, 0.8, 0.8, 1),
                                    theme_text_color="Custom", text_color=(0, 0, 0, 1))
        save_btn = MDRaisedButton(text="Save", md_bg_color=(0.2, 0.6, 0.2, 1))
        dialog = MDDialog(type="custom", content_cls=box, buttons=[cancel_btn, save_btn])
        cancel_btn.bind(on_release=lambda x: dialog.dismiss())
        save_btn.bind(on_release=lambda x: callback(text_input.text, dialog))
        dialog.open()

    def show_edit_name(self, instance):
        self.show_dialog("Edit Name", "New Name", self.save_name)

    def show_edit_phone(self, instance):
        self.show_dialog("Edit Phone", "New Phone", self.save_phone)

    def save_name(self, new_name, dialog):
        dialog.dismiss()
        try:
            res = requests.post(f"{SERVER_URL}/update_name",
                                json={"phone": current_user["phone"], "new_name": new_name},
                                timeout=30, verify=False)
            data = res.json()
            if "message" in data:
                current_user["name"] = new_name
                save_user(current_user["phone"], new_name)
                self.show_banner("Name Changed!", "green")
            else:
                self.show_banner(data.get("error", "Error"), "red")
        except:
            self.show_banner("Connection Error", "red")

    def save_phone(self, new_phone, dialog):
        dialog.dismiss()
        try:
            res = requests.post(f"{SERVER_URL}/update_phone",
                                json={"old_phone": current_user["phone"], "new_phone": new_phone},
                                timeout=30, verify=False)
            data = res.json()
            if "message" in data:
                current_user["phone"] = new_phone
                save_user(new_phone, current_user["name"])
                self.show_banner("Phone Changed!", "green")
            else:
                self.show_banner(data.get("error", "Error"), "red")
        except:
            self.show_banner("Connection Error", "red")

    def mark_ready(self, instance):
        try:
            requests.post(f"{SERVER_URL}/members/{current_user['phone']}/ready",
                          timeout=30, verify=False)
            self.is_ready = True
            self.show_banner("You are Ready!", "green")
            self.update_buttons()
            self.update_count()
        except:
            self.show_banner("Connection Error", "red")

    def mark_not_ready(self, instance):
        try:
            requests.post(f"{SERVER_URL}/members/{current_user['phone']}/unready",
                          timeout=30, verify=False)
            self.is_ready = False
            self.show_banner("Removed from list", "red")
            self.update_buttons()
            self.update_count()
        except:
            self.show_banner("Connection Error", "red")

    def show_banner(self, text, color):
        banner = MDRaisedButton(
            text=text,
            md_bg_color=(0, 1, 0, 1) if color == "green" else (1, 0, 0, 1),
            pos_hint={"center_x": 0.5, "top": 0.95},
            size_hint=(0.8, None),
            height=50,
            disabled=True
        )
        self.add_widget(banner)
        threading.Thread(target=self.remove_banner, args=(banner,), daemon=True).start()

    def remove_banner(self, banner):
        time.sleep(2)
        Clock.schedule_once(lambda dt: self.remove_widget(banner))

    def show_members_list(self, instance):
        self.manager.current = "list"


class ListScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_widget(Image(source='images/pitch.png', allow_stretch=True, keep_ratio=False))

        self.main_layout = MDBoxLayout(orientation='vertical', padding=20, spacing=10)

        top_bar = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        back_btn = MDIconButton(icon="close", theme_icon_color="Custom", icon_color=(1, 1, 1, 1))
        back_btn.bind(on_release=lambda x: setattr(self.manager, 'current', 'main'))
        top_bar.add_widget(back_btn)
        top_bar.add_widget(MDLabel(text="Ready List", theme_text_color="Custom",
                                   text_color=(1, 1, 1, 1), valign="center"))
        self.main_layout.add_widget(top_bar)

        self.list_layout = MDBoxLayout(orientation='vertical', spacing=5)
        self.main_layout.add_widget(self.list_layout)

        self.add_widget(self.main_layout)

    def on_enter(self):
        self.list_layout.clear_widgets()
        try:
            res = requests.get(f"{SERVER_URL}/members", timeout=30, verify=False)
            data = res.json()
            members = data.get("members", [])
            ready_members = [m for m in members if m["is_ready"]]

            if not ready_members:
                self.list_layout.add_widget(
                    MDLabel(text="No one is ready yet", halign="center",
                            theme_text_color="Custom", text_color=(1, 1, 1, 1))
                )
            else:
                for m in ready_members:
                    box = MDBoxLayout(orientation='vertical', size_hint_y=None, height=60)
                    box.add_widget(MDLabel(text=m["name"], theme_text_color="Custom",
                                           text_color=(1, 1, 1, 1), bold=True))
                    box.add_widget(MDLabel(text=m["phone"], theme_text_color="Custom",
                                           text_color=(0.8, 0.8, 0.8, 1), font_style="Caption"))
                    self.list_layout.add_widget(box)
        except:
            self.list_layout.add_widget(
                MDLabel(text="Connection Error", halign="center",
                        theme_text_color="Custom", text_color=(1, 0, 0, 1))
            )


class FootballApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Green"
        sm = MDScreenManager()
        sm.add_widget(SplashScreen(name="splash"))
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(MainScreen(name="main"))
        sm.add_widget(ListScreen(name="list"))
        return sm


if __name__ == "__main__":
    FootballApp().run()