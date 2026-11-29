import json
import os
import threading
import urllib.parse
import urllib.request
import webbrowser

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.utils import get_color_from_hex

APP_NAME = "Al-Noor Islamic Library"
GREEN = get_color_from_hex("#124734")
GOLD = get_color_from_hex("#D6B35A")
CREAM = get_color_from_hex("#F7F4EA")
DARK = get_color_from_hex("#20332B")

LANGUAGES = [
    ("All languages", ""), ("English", "en"), ("Arabic", "ar"),
    ("Hausa", "ha"), ("Yoruba", "yo"), ("French", "fr"),
    ("Urdu", "ur"), ("Indonesian", "id"), ("Swahili", "sw"),
    ("Turkish", "tr"), ("Persian", "fa"), ("Malay", "ms"),
    ("Bengali", "bn"), ("Spanish", "es"), ("Portuguese", "pt"),
    ("German", "de"),
]
UI_TEXT = {
    "English": ("Search Islamic books, authors or topics...", "Search books", "Favourites", "About", "Choose a subject to discover books."),
    "Arabic": ("ابحث عن كتاب أو مؤلف أو موضوع...", "بحث الكتب", "المفضلة", "حول", "اختر موضوعاً لاستكشاف الكتب."),
    "Hausa": ("Nemo littattafai, marubuta ko batutuwa...", "Nemo littattafai", "Abubuwan da aka fi so", "Game da", "Zaɓi fanni don nemo littattafai."),
    "Yoruba": ("Wa awọn iwe, awọn onkọwe tabi koko-ọrọ...", "Wa awọn iwe", "Awọn ayanfẹ", "Nipa", "Yan ẹka kan lati wa awọn iwe."),
    "French": ("Rechercher des livres, auteurs ou sujets...", "Rechercher", "Favoris", "À propos", "Choisissez un sujet pour découvrir des livres."),
    "Urdu": ("کتاب، مصنف یا موضوع تلاش کریں...", "کتابیں تلاش کریں", "پسندیدہ", "تعارف", "کتابیں تلاش کرنے کے لیے موضوع منتخب کریں۔"),
    "Indonesian": ("Cari buku, penulis, atau topik...", "Cari buku", "Favorit", "Tentang", "Pilih topik untuk menemukan buku."),
    "Swahili": ("Tafuta vitabu, waandishi au mada...", "Tafuta vitabu", "Vipendwa", "Kuhusu", "Chagua mada ili kupata vitabu."),
    "Turkish": ("Kitap, yazar veya konu ara...", "Kitap ara", "Favoriler", "Hakkında", "Kitapları keşfetmek için konu seçin."),
    "Persian": ("جستجوی کتاب، نویسنده یا موضوع...", "جستجوی کتاب", "علاقه‌مندی‌ها", "درباره", "برای یافتن کتاب یک موضوع انتخاب کنید."),
}
CATEGORIES = [
    ("Qur'an & Translation", "Quran Islamic translation"),
    ("Hadith", "Hadith Sahih Bukhari Muslim"),
    ("Tafsir", "Quran Tafsir"),
    ("Fiqh", "Islamic fiqh jurisprudence"),
    ("Prophets & Seerah", "Stories of the Prophets Seerah"),
    ("Islamic History", "Islamic history"),
    ("Arabic Language", "Arabic language grammar"),
    ("Children's Islamic Books", "Islamic books for children"),
]

class LibraryApp(App):
    def build(self):
        self.title = APP_NAME
        self.favourites_path = os.path.join(self.user_data_dir, "favourites.json")
        self.favourites = self.load_favourites()
        self.selected_ui_language = 'English'
        self.selected_book_language = ''
        self.root_box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        self.root_box.canvas.before.clear()
        with self.root_box.canvas.before:
            from kivy.graphics import Color, Rectangle
            Color(*CREAM)
            self.bg = Rectangle(pos=self.root_box.pos, size=self.root_box.size)
        self.root_box.bind(pos=self._update_bg, size=self._update_bg)

        header = BoxLayout(size_hint_y=None, height=dp(62), padding=(dp(8), 0))
        title = Label(text="[b]☾ AL-NOOR ISLAMIC LIBRARY[/b]", markup=True,
                      color=GREEN, font_size="20sp", halign="left", valign="middle")
        title.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        header.add_widget(title)
        self.root_box.add_widget(header)

        selectors = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        ui_names = [f"Interface: {name}" for name in UI_TEXT]
        self.ui_spinner = Spinner(text="Interface: English", values=ui_names)
        self.ui_spinner.bind(text=self.change_ui_language)
        self.lang_spinner = Spinner(text="Books: All languages",
                                    values=[f"Books: {name}" for name, code in LANGUAGES])
        self.lang_spinner.bind(text=self.change_book_language)
        selectors.add_widget(self.ui_spinner)
        selectors.add_widget(self.lang_spinner)
        self.root_box.add_widget(selectors)

        self.search = TextInput(hint_text="Search Islamic books, authors or topics...",
                                multiline=False, size_hint_y=None, height=dp(46),
                                background_color=(1,1,1,1), foreground_color=DARK,
                                cursor_color=GREEN)
        self.search.bind(on_text_validate=lambda *_: self.search_books())
        self.root_box.add_widget(self.search)

        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        self.search_button = Button(text="Search books", background_normal="", background_color=GREEN, color=(1,1,1,1))
        self.search_button.bind(on_release=lambda *_: self.search_books())
        self.fav_button = Button(text="Favourites", background_normal="", background_color=GREEN, color=(1,1,1,1))
        self.fav_button.bind(on_release=lambda *_: self.show_favourites())
        self.about_button = Button(text="About", background_normal="", background_color=GREEN, color=(1,1,1,1))
        self.about_button.bind(on_release=lambda *_: self.show_about())
        actions.add_widget(self.search_button)
        actions.add_widget(self.fav_button)
        actions.add_widget(self.about_button)
        self.root_box.add_widget(actions)

        self.status = Label(text="Explore Islamic books from Google Books and open-access collections.",
                            color=DARK, size_hint_y=None, height=dp(48),
                            halign="left", valign="middle")
        self.status.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        self.root_box.add_widget(self.status)

        self.scroll = ScrollView()
        self.results = GridLayout(cols=1, spacing=dp(8), size_hint_y=None, padding=(0, dp(4)))
        self.results.bind(minimum_height=self.results.setter("height"))
        self.scroll.add_widget(self.results)
        self.root_box.add_widget(self.scroll)

        self.show_categories()
        return self.root_box

    def _update_bg(self, *_):
        self.bg.pos = self.root_box.pos
        self.bg.size = self.root_box.size

    def load_favourites(self):
        try:
            with open(self.favourites_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    def save_favourites(self):
        os.makedirs(os.path.dirname(self.favourites_path), exist_ok=True)
        with open(self.favourites_path, "w", encoding="utf-8") as f:
            json.dump(self.favourites, f, ensure_ascii=False, indent=2)

    def change_ui_language(self, spinner, value):
        name = value.replace("Interface: ", "")
        labels = UI_TEXT.get(name)
        if labels:
            self.selected_ui_language = name
            self.search.hint_text, self.search_button.text, self.fav_button.text, self.about_button.text, prompt = labels
            self.search.halign = "right" if name in ("Arabic", "Urdu", "Persian") else "left"
            self.status.text = prompt

    def change_book_language(self, spinner, value):
        name = value.replace("Books: ", "")
        self.selected_book_language = dict(LANGUAGES).get(name, "")
        self.status.text = f"Book language filter: {name}. Search to apply it."

    def clear_results(self):
        self.results.clear_widgets()

    def show_categories(self):
        self.clear_results()
        self.status.text = UI_TEXT.get(self.selected_ui_language, UI_TEXT["English"])[4]
        for name, query in CATEGORIES:
            btn = Button(text=name + "   ›", size_hint_y=None, height=dp(54),
                         background_normal="", background_color=(1,1,1,1),
                         color=GREEN, halign="left")
            btn.bind(on_release=lambda _, q=query, n=name: self.category_search(q, n))
            self.results.add_widget(btn)

    def category_search(self, query, name):
        self.search.text = query
        self.fetch_books(query, label=name)

    def search_books(self):
        query = self.search.text.strip()
        if not query:
            self.status.text = "Enter a title, author or topic to search."
            return
        self.fetch_books(query)

    def fetch_books(self, query, label=None):
        self.clear_results()
        self.status.text = "Searching Google Books..."
        threading.Thread(target=self._fetch_worker, args=(query, label), daemon=True).start()

    def _fetch_worker(self, query, label):
        api_params = {"q": query, "maxResults": 30, "printType": "books"}
        if self.selected_book_language:
            api_params["langRestrict"] = self.selected_book_language
        params = urllib.parse.urlencode(api_params)
        url = "https://www.googleapis.com/books/v1/volumes?" + params
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AlNoorLibrary/1.0"})
            with urllib.request.urlopen(req, timeout=20) as response:
                data = json.loads(response.read().decode("utf-8"))
            items = data.get("items", [])
            Clock.schedule_once(lambda dt: self.display_books(items, label or query), 0)
        except Exception as exc:
            Clock.schedule_once(lambda dt: self.show_error(str(exc)), 0)

    def display_books(self, items, label):
        self.clear_results()
        if not items:
            self.status.text = f"No results found for {label}. Try another search."
            return
        self.status.text = f"Results for: {label}  •  {len(items)} shown"
        for item in items:
            info = item.get("volumeInfo", {})
            title = info.get("title", "Untitled")
            authors = ", ".join(info.get("authors", ["Author not listed"]))
            description = info.get("description", "No description supplied.")
            link = info.get("infoLink") or info.get("previewLink") or ""
            book = {"id": item.get("id", ""), "title": title, "authors": authors,
                    "description": description, "link": link}
            card = BoxLayout(orientation="vertical", size_hint_y=None,
                             height=dp(150), padding=dp(8), spacing=dp(3))
            title_lbl = Label(text=f"[b]{title}[/b]", markup=True, color=GREEN,
                              size_hint_y=None, height=dp(30), halign="left", valign="middle")
            title_lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            author_lbl = Label(text=authors, color=DARK, size_hint_y=None,
                               height=dp(24), halign="left", valign="middle")
            author_lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            desc = Label(text=description[:170].replace("\n", " ") + ("…" if len(description) > 170 else ""),
                         color=DARK, halign="left", valign="top")
            desc.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            row = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(6))
            open_btn = Button(text="View book", background_normal="", background_color=GREEN)
            open_btn.bind(on_release=lambda _, b=book: self.open_book(b))
            fav_btn = Button(text="☆ Save", size_hint_x=None, width=dp(100),
                             background_normal="", background_color=GOLD, color=DARK)
            fav_btn.bind(on_release=lambda _, b=book, btn=fav_btn: self.toggle_favourite(b, btn))
            row.add_widget(open_btn)
            row.add_widget(fav_btn)
            card.add_widget(title_lbl)
            card.add_widget(author_lbl)
            card.add_widget(desc)
            card.add_widget(row)
            self.results.add_widget(card)

    def open_book(self, book):
        if book.get("link"):
            webbrowser.open(book["link"])
        else:
            self.popup("Book information", "No preview link was supplied for this title.")

    def toggle_favourite(self, book, button=None):
        ids = [b.get("id") for b in self.favourites]
        if book.get("id") in ids:
            self.favourites = [b for b in self.favourites if b.get("id") != book.get("id")]
            if button:
                button.text = "☆ Save"
        else:
            self.favourites.append(book)
            if button:
                button.text = "★ Saved"
        self.save_favourites()

    def show_favourites(self):
        self.clear_results()
        self.status.text = f"Saved books: {len(self.favourites)}"
        for book in self.favourites:
            btn = Button(text=f"{book.get('title')} — {book.get('authors')}",
                         size_hint_y=None, height=dp(58), background_normal="",
                         background_color=(1,1,1,1), color=GREEN)
            btn.bind(on_release=lambda _, b=book: self.open_book(b))
            self.results.add_widget(btn)
        if not self.favourites:
            self.status.text = "You have not saved any books yet."

    def show_error(self, message):
        self.status.text = "Could not connect. Check your internet and try again."
        self.popup("Connection problem", message[:500])

    def show_about(self):
        self.popup("About Al-Noor", "Al-Noor is an Islamic book discovery library. It searches Google Books and opens the publisher or Google Books page. Availability, previews and download rights depend on each title. It does not copy or host copyrighted books.")

    def popup(self, title, message):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        lbl = Label(text=message, color=DARK)
        close = Button(text="Close", size_hint_y=None, height=dp(44),
                       background_normal="", background_color=GREEN)
        content.add_widget(lbl)
        content.add_widget(close)
        pop = Popup(title=title, content=content, size_hint=(0.88, 0.55))
        close.bind(on_release=pop.dismiss)
        pop.open()

if __name__ == "__main__":
    LibraryApp().run()
