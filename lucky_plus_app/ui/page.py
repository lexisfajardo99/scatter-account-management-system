"""Base class that every screen inherits from."""
import tkinter as tk

from config import Theme
from ui.widgets import ScrollFrame


class Page(tk.Frame):
    """
    One screen of the app.
      scrollable     - set True to scroll with the mouse wheel. Build widgets inside self.body
      show_scrollbar - set True to ALSO show a scroll bar (it hides when not needed)
      build()        - create the widgets (runs once)
      on_show()      - runs every time the screen is opened (refresh data here)
      update_balance - runs when the user's balance changes
    """
    scrollable = False
    show_scrollbar = False

    def __init__(self, app):
        super().__init__(app.container, bg=Theme.BG)
        self.app = app
        if self.scrollable:
            self._scroll = ScrollFrame(self, show_scrollbar=self.show_scrollbar)
            self._scroll.pack(fill="both", expand=True)
            self.body = self._scroll.body
        else:
            self.body = self
        self.build()

    def build(self):
        raise NotImplementedError

    def on_show(self, **options):
        pass

    def update_balance(self, balance):
        pass

    def scroll_to_top(self):
        if self.scrollable:
            self._scroll.to_top()
