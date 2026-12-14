"""Small reusable pieces used by many screens (so the design stays the same everywhere)."""
import tkinter as tk
from tkinter import ttk

from config import Config, Theme


def money(amount):
    return f"{Config.CURRENCY} {amount:,.2f}"


def round_rect(canvas, x1, y1, x2, y2, r=20, **kw):
    """Draw a rounded rectangle on a canvas."""
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


def bind_all_children(widget, command):
    """Make a whole row clickable, including everything inside it."""
    widget.bind("<Button-1>", lambda e: command())
    for child in widget.winfo_children():
        bind_all_children(child, command)


class LuckyLogo(tk.Frame):
    """LUCKY PLUS logo: five colored letter tiles + PLUS."""

    def __init__(self, parent, tile_size=12, text_size=14, bg=Theme.HEADER):
        super().__init__(parent, bg=bg)
        for letter, color in zip("LUCKY", Theme.LOGO_COLORS):
            tk.Label(self, text=letter, bg=color, fg=Theme.WHITE, width=2,
                     font=(Theme.BOLD, tile_size)).pack(side="left", padx=1)
        tk.Label(self, text=" PLUS", bg=bg, fg=Theme.WHITE,
                 font=(Theme.BOLD, text_size)).pack(side="left")


class FlatButton(tk.Label):
    """A flat clickable label (looks the same on Windows, Mac and Linux)."""

    def __init__(self, parent, text, command, bg, fg=Theme.WHITE, size=12, pady=10, **kw):
        super().__init__(parent, text=text, bg=bg, fg=fg, font=(Theme.FONT, size, "bold"),
                         pady=pady, cursor="hand2", **kw)
        self._command = command
        self.bind("<Button-1>", lambda e: self._command())

    def set_style(self, bg, fg):
        self.configure(bg=bg, fg=fg)


class LabeledEntry(tk.Frame):
    """A caption with a text box under it."""

    def __init__(self, parent, caption, show=None, bg=Theme.PANEL, on_enter=None, width=30):
        super().__init__(parent, bg=bg)
        tk.Label(self, text=caption, bg=bg, fg=Theme.MUTED,
                 font=(Theme.FONT, 9, "bold")).pack(anchor="w", pady=(8, 2))
        self.entry = tk.Entry(self, show=show, width=width, font=(Theme.FONT, 12), relief="flat",
                              bg=Theme.INPUT, fg=Theme.DARK_TEXT,
                              insertbackground=Theme.DARK_TEXT)
        self.entry.pack(fill="x", ipady=6)
        if on_enter:
            self.entry.bind("<Return>", lambda e: on_enter())

    def get(self):
        return self.entry.get()

    def set(self, text):
        self.clear()
        self.entry.insert(0, text)

    def clear(self):
        self.entry.delete(0, "end")

    def focus(self):
        self.entry.focus_set()


class TopBar(tk.Frame):
    """Back arrow + title, used at the top of inner pages."""

    def __init__(self, parent, title, on_back, title_color=Theme.WHITE):
        super().__init__(parent, bg=Theme.BG)
        back = tk.Label(self, text="←", bg=Theme.PANEL, fg=Theme.WHITE,
                        font=(Theme.FONT, 14), width=3, cursor="hand2")
        back.pack(side="left")
        back.bind("<Button-1>", lambda e: on_back())
        self._title = tk.Label(self, text=title, bg=Theme.BG, fg=title_color,
                               font=(Theme.EMOJI, 16, "bold"))
        self._title.pack(side="left", padx=12)

    def set_title(self, text):
        self._title.config(text=text)


class ScrollFrame(tk.Frame):
    """
    A frame you can scroll with the MOUSE WHEEL (or touchpad) anywhere on the page.
    Put your widgets inside  .body

    The scroll bar is optional (show_scrollbar). When it is on, it only appears
    when the content is taller than the window, and hides itself otherwise.
    """
    STEP = 3        # how far one wheel click scrolls (1 unit = 20 pixels)

    def __init__(self, parent, bg=Theme.BG, show_scrollbar=False):
        super().__init__(parent, bg=bg)
        self._show_scrollbar = show_scrollbar
        self._bar_visible = False

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, yscrollincrement=20)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview,
                                       style="Lucky.Vertical.TScrollbar")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.body = tk.Frame(self.canvas, bg=bg)
        self._window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.body.bind("<Configure>", self._on_content_resize)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):  # Windows/Mac, Linux
            self.bind_all(event, self.on_wheel, add="+")

    # ---- layout ----------------------------------------------------------
    def _on_content_resize(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self._update_scrollbar()

    def _on_canvas_resize(self, event):
        self.canvas.itemconfigure(self._window, width=event.width)  # content = window width
        self._update_scrollbar()

    def _needs_scroll(self):
        return self.body.winfo_reqheight() > self.canvas.winfo_height()

    def _update_scrollbar(self):
        wanted = self._show_scrollbar and self._needs_scroll()
        if wanted and not self._bar_visible:
            self.scrollbar.pack(side="right", fill="y", before=self.canvas)
            self._bar_visible = True
        elif not wanted and self._bar_visible:
            self.scrollbar.pack_forget()
            self._bar_visible = False

    # ---- mouse wheel -----------------------------------------------------
    def _pointer_is_over_me(self):
        """True only if the mouse is on THIS page (pages are stacked on each other)."""
        try:
            widget = self.winfo_containing(*self.winfo_pointerxy())
        except (KeyError, tk.TclError):
            return False
        while widget is not None:
            if widget is self:
                return True
            widget = widget.master
        return False

    def on_wheel(self, event):
        if not self._needs_scroll() or not self._pointer_is_over_me():
            return
        if event.num == 4:            # Linux wheel up
            step = -1
        elif event.num == 5:          # Linux wheel down
            step = 1
        else:                         # Windows / Mac
            step = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(step * self.STEP, "units")

    def to_top(self):
        self.canvas.yview_moveto(0)
