from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.uix.image import Image
from kivy.uix.video import Video
import os

NOTES_FILE = "notes.txt"
USERS_FILE = "users.txt"

# ============ USERS SYSTEM ============

def load_users():
    users = {}
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if "|" in line:
                    u, p = line.strip().split("|", 1)
                    users[u] = p
    return users

def save_user(username, password):
    # добавляем в файл новую пару username|password
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{username}|{password}\n")


# ============ NOTES SYSTEM ============

def load_notes():
    if not os.path.exists(NOTES_FILE):
        return []
    notes = []
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "|" in line:
                text, tags = line.split("|", 1)
                tags = tags.split(",") if tags else []
            else:
                text, tags = line, []
            notes.append({"text": text, "tags": tags})
    return notes

def save_notes(notes):
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        for n in notes:
            f.write(f"{n['text']}|{','.join(n['tags'])}\n")


# ============ FULLSCREEN LOGIN ============

class LoginScreen(FloatLayout):
    def __init__(self, on_success, **kwargs):
        super().__init__(**kwargs)
        self.on_success = on_success
        self.users = load_users()

        with self.canvas.before:
            Color(0, 0, 0, 0.7)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(size=self.update_bg, pos=self.update_bg)

        layout = BoxLayout(orientation='vertical', spacing=20, padding=[60, 60, 60, 60])

        # ================= ВИДЕО-ЛОГОТИП =================
        try:
            self.logo = Video(
                source="nvideo.mp4",
                state='play',
                options={'eos': 'stop'},
                allow_stretch=True,
                keep_ratio=True,
                size_hint=(None, None),
                height=210,   # увеличенный логотип
            )

            def stop_after_once(instance, value):
                if value == "stop":
                    instance.state = "stop"
            self.logo.bind(state=stop_after_once)

        except:
            self.logo = Label(
                text="[b]VIDEO LOGO[/b]",
                markup=True,
                font_size=50
            )

        # ——— ОБВОДКА + обертка ———
        logo_wrapper = FloatLayout(size_hint=(None, None))
        logo_wrapper.bind(size=self.update_wrapper_center, pos=self.update_wrapper_center)

        with logo_wrapper.canvas.before:
            # --- МЯГКОЕ СВЕЧЕНИЕ ---
            Color(0.3, 0.5, 1, 0.55)  # нежно-голубое свечение
            self.glow = RoundedRectangle(
                radius=[180],
                pos=(logo_wrapper.x - 40, logo_wrapper.y - 40),
                size=(logo_wrapper.width + 80, logo_wrapper.height + 80)
            )

            # --- ОСНОВНАЯ РАМКА ---
            Color(1, 1, 1, 0.25)
            self.logo_border = RoundedRectangle(
                radius=[25],
                pos=logo_wrapper.pos,
                size=logo_wrapper.size
            )

        logo_wrapper.add_widget(self.logo)
        layout.add_widget(logo_wrapper)

        anim_logo = Animation(opacity=1, duration=0.8, t='out_cubic')
        self.logo.opacity = 0
        anim_logo.start(self.logo)

        # ================= ДАЛЬШЕ ИДУТ ПОЛЯ ВВОДА =================

        self.username = TextInput(
            hint_text="Логин",
            multiline=False,
            font_size=22,
            size_hint_y=None,
            height=60,
            background_color=(0.2, 0.2, 0.2, 1),
            foreground_color=(1, 1, 1, 1)
        )

        self.password = TextInput(
            hint_text="Пароль",
            multiline=False,
            password=True,
            font_size=22,
            size_hint_y=None,
            height=60,
            background_color=(0.2, 0.2, 0.2, 1),
            foreground_color=(1, 1, 1, 1)
        )

        layout.add_widget(self.username)
        layout.add_widget(self.password)

        btn_login = Button(
            text="Войти",
            size_hint_y=None, height=60,
            background_color=(0.15, 0.5, 1, 1),
            font_size=22
        )
        btn_reg = Button(
            text="Регистрация",
            size_hint_y=None, height=60,
            background_color=(0.3, 0.3, 0.3, 1),
            font_size=22
        )

        btn_login.bind(on_release=self.login)
        btn_reg.bind(on_release=self.register)

        layout.add_widget(btn_login)
        layout.add_widget(btn_reg)

        layout.size_hint = (0.8, 0.8)
        layout.pos_hint = {"center_x": 0.5, "center_y": 0.5}

        self.add_widget(layout)

    def update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def update_wrapper_center(self, instance, *args):
        instance.pos_hint = {"center_x": 0.5}

    def update_logo_border(self, instance, *args):
        self.logo_border.pos = instance.pos
        self.logo_border.size = instance.size

        self.glow.pos = (instance.pos[0] - 40, instance.pos[1] - 40)
        self.glow.size = (instance.size[0] + 80, instance.size[1] + 80)

    def login(self, *args):
        u, p = self.username.text.strip(), self.password.text.strip()
        if not u or not p:
            self.show_error("Введите логин и пароль")
            return
        if u not in self.users or self.users[u] != p:
            self.show_error("Неверный логин или пароль")
            return
        # успешный вход
        self.on_success(u)

    def register(self, *args):
        u, p = self.username.text.strip(), self.password.text.strip()
        if not u or not p:
            self.show_error("Введите логин и пароль")
            return
        if u in self.users:
            self.show_error("Пользователь уже существует")
            return
        save_user(u, p)
        self.users[u] = p
        self.on_success(u)

    def show_error(self, msg):
        Popup(title="Ошибка", content=Label(text=msg), size_hint=(0.7, 0.3)).open()


# ============ POPUP EDIT ============

class NoteDialog(Popup):
    def __init__(self, note=None, on_save=None, **kwargs):
        super().__init__(**kwargs)
        self.title = "Редактирование" if note else "Создание заметки"
        self.size_hint = (0.85, 0.55)
        self.auto_dismiss = False
        self.on_save = on_save
        self.note = note

        layout = BoxLayout(orientation="vertical", spacing=12, padding=12)

        self.text_input = TextInput(text=note["text"] if note else "", multiline=True)
        self.tags_input = TextInput(text=",".join(note["tags"]) if note else "", hint_text="Теги через запятую")

        layout.add_widget(self.text_input)
        layout.add_widget(self.tags_input)

        btns = BoxLayout(size_hint_y=None, height=45, spacing=10)
        save_btn = Button(text="Сохранить", background_color=(0.17, 0.45, 1, 1))
        cancel_btn = Button(text="Отмена", background_color=(0.5, 0.5, 0.5, 1))
        save_btn.bind(on_release=self.save)
        cancel_btn.bind(on_release=lambda *a: self.dismiss())
        btns.add_widget(cancel_btn)
        btns.add_widget(save_btn)

        layout.add_widget(btns)
        self.add_widget(layout)

    def save(self, *args):
        data = {
            "text": self.text_input.text.strip(),
            "tags": [t.strip() for t in self.tags_input.text.split(",") if t.strip()]
        }
        if self.on_save:
            self.on_save(data)
        self.dismiss()


# ============ NOTE CARD ============

class NoteCard(FloatLayout):
    def __init__(self, note, on_edit, on_delete, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = 90
        self.note = note

        with self.canvas.before:
            Color(0.15, 0.15, 0.15, 1)
            self.rect = RoundedRectangle(radius=[12], pos=self.pos, size=self.size)
        self.bind(pos=self.update_rect, size=self.update_rect)

        self.label = Label(
            text=self.format_text(note),
            markup=True,
            valign="top",
            halign="left",
            text_size=(self.width - 140, None),
            pos=(15, 15),
            size_hint=(None, None)
        )
        self.label.bind(texture_size=self.label.setter("size"))
        self.add_widget(self.label)

        edit_btn = Button(text="", size_hint=(None, None), size=(50, 40),
                          pos=(self.width - 100, 25),
                          background_color=(0.17, 0.45, 1, 1))
        delete_btn = Button(text="", size_hint=(None, None), size=(50, 40),
                            pos=(self.width - 50, 25),
                            background_color=(1, 0.2, 0.2, 1))
        edit_btn.bind(on_release=lambda *a: on_edit(note))
        delete_btn.bind(on_release=lambda *a: on_delete(note))

        self.add_widget(edit_btn)
        self.add_widget(delete_btn)

        self.bind(size=self.update_positions, pos=self.update_positions)

    def format_text(self, note):
        tags = " ".join([f"[color=#2B74FF]#{t}[/color]" for t in note["tags"]])
        return f"{note['text']}\n{tags}"

    def update_rect(self, *args):
        self.rect.pos, self.rect.size = self.pos, self.size

    def update_positions(self, *args):
        # children порядок: последний добавленный — первый в списке children
        if len(self.children) >= 2:
            self.children[1].pos = (self.width - 100, 25)  # edit
            self.children[0].pos = (self.width - 50, 25)   # delete
        self.label.text_size = (self.width - 140, None)


# ============ MAIN APP ============

class NotesApp(App):
    def build(self):
        self.root_widget = FloatLayout()
        self.show_login()
        return self.root_widget

    def show_login(self):
        self.root_widget.clear_widgets()
        self.root_widget.add_widget(LoginScreen(on_success=self.start_app))

    def start_app(self, username):
        self.username = username
        self.notes = load_notes()
        self.filtered_notes = self.notes.copy()

        self.root_widget.clear_widgets()

        root = self.root_widget

        with root.canvas.before:
            # background.png должен быть в той же папке или укажи другой путь
            self.bg_rect = Rectangle(source='background.png', pos=root.pos, size=root.size)
        root.bind(pos=self.update_bg, size=self.update_bg)

        main = BoxLayout(orientation="vertical", spacing=6, padding=6)
        root.add_widget(main)

        # === ПОИСК ===
        search_panel = BoxLayout(size_hint_y=None, height=50, spacing=10)
        self.search = TextInput(hint_text=f"Поиск... ({username})",
                                background_color=(0.2, 0.2, 0.2, 0.7),
                                foreground_color=(1, 1, 1, 1))
        self.search.bind(text=self.filter_notes)
        search_panel.add_widget(self.search)
        main.add_widget(search_panel)

        # === ВЫЙТИ ===
        logout_panel = BoxLayout(size_hint_y=None, height=45, spacing=10, padding=[0, 0, 0, 5])
        logout_btn = Button(
            text="Выйти",
            background_color=(1, 0.25, 0.25, 1),
            color=(1, 1, 1, 1)
        )
        logout_btn.bind(on_release=lambda *a: self.show_login())
        logout_panel.add_widget(logout_btn)
        main.add_widget(logout_panel)

        # === СПИСОК ЗАМЕТОК ===
        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=8, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))
        self.scroll.add_widget(self.list_layout)
        main.add_widget(self.scroll)

        # === ДОБАВИТЬ ===
        add_btn = Button(text="Добавить заметку", size_hint_y=None, height=50,
                         background_color=(0.17, 0.45, 1, 0.8))
        add_btn.bind(on_release=self.add_note)
        main.add_widget(add_btn)

        self.render_notes()

    def update_bg(self, instance, *args):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

    def render_notes(self):
        self.list_layout.clear_widgets()
        for n in self.filtered_notes:
            self.list_layout.add_widget(
                NoteCard(n, on_edit=self.edit_note, on_delete=self.delete_note)
            )

    def filter_notes(self, instance, value):
        q = value.lower()
        self.filtered_notes = [
            n for n in self.notes
            if q in n["text"].lower() or any(q in t.lower() for t in n["tags"])
        ]
        self.render_notes()

    def add_note(self, *args):
        NoteDialog(on_save=self.save_new_note).open()

    def save_new_note(self, data):
        self.notes.append(data)
        save_notes(self.notes)
        self.filtered_notes = self.notes.copy()
        self.render_notes()

    def edit_note(self, note):
        NoteDialog(note=note, on_save=lambda nd: self.update_note(note, nd)).open()

    def update_note(self, old_note, new):
        old_note.update(new)
        save_notes(self.notes)
        self.render_notes()

    def delete_note(self, note):
        self.notes.remove(note)
        save_notes(self.notes)
        self.filtered_notes = self.notes.copy()
        self.render_notes()


if __name__ == "__main__":
    NotesApp().run()



