"""Desktop text editor; callbacks update host state, never the ARM runtime."""
from desktop_gl import glfw


class TextOverlay:
    def __init__(self, graphics, visible=True):
        self.graphics = graphics
        self.visible = visible
        self.window = None
        self.editor = None
        self.current = None
        self.dismissed = None
        self.finish_requested = False

    def sync(self, entry):
        if entry is None or not entry.active or entry is not self.current:
            self.close()
        if entry is None or not entry.active or entry is self.dismissed or self.window is not None:
            return
        import tkinter as tk
        from tkinter import ttk
        self.current = entry
        self.finish_requested = False
        self.window = tk.Tk()
        self.window.withdraw()
        self.window.title("Nemo's Reef — Text entry")
        self.window.resizable(False, False)
        content = ttk.Frame(self.window, padding=16)
        content.pack(fill="both", expand=True)
        ttk.Label(content, text=entry.placeholder or "Enter text, then choose Done to return to the game.",
                  wraplength=380).pack(fill="x", pady=(0, 10))
        self.variable = tk.StringVar(master=self.window, value=entry.text)
        self.initial = entry.text
        self.editor = ttk.Entry(content, textvariable=self.variable, width=28,
                                justify={0: "left", 1: "right", 2: "center"}.get(entry.text_align, "left"))
        self.editor.pack(fill="x")

        def changed(*arguments):
            entry.replace_edited(self.variable.get())
            if self.variable.get() != entry.text:
                self.variable.set(entry.text)

        self.variable.trace_add("write", changed)
        self.editor.bind("<Return>", self.finish)
        self.editor.bind("<KP_Enter>", self.finish)
        self.editor.bind("<Escape>", self.cancel)
        # Losing focus must not discard the editor before the user can type.
        self.window.protocol("WM_DELETE_WINDOW", self.cancel)
        actions = ttk.Frame(content)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text="Done", command=self.finish).pack(side="right")
        ttk.Button(actions, text="Cancel", command=self.cancel).pack(side="right", padx=(0, 8))
        self.window.update_idletasks()
        left, top, sx, sy = self.layout()
        x = max(0, int(left + entry.x * sx))
        y = max(0, int(top + entry.y * sy))
        x = min(x, max(0, self.window.winfo_screenwidth() - self.window.winfo_reqwidth()))
        y = min(y, max(0, self.window.winfo_screenheight() - self.window.winfo_reqheight()))
        self.window.geometry(f"+{x}+{y}")
        self.editor.selection_range(0, "end")
        self.editor.icursor("end")
        if self.visible:
            self.window.deiconify()
            self.window.lift()
            self.window.attributes("-topmost", True)
            self.window.after_idle(self.editor.focus_force)

    def finish(self, event=None):
        self.finish_requested = True
        return "break"

    def cancel(self, event=None):
        self.current.replace(self.initial)
        self.finish_requested = True
        return "break"

    def accepts_keyboard(self):
        return (self.window is not None and self.editor is not None and
                self.current is not None and self.current.active and not self.finish_requested)

    def character(self, codepoint):
        """Accept GLFW characters too when the game retains keyboard focus."""
        if not self.accepts_keyboard():
            return
        char = chr(codepoint)
        if char.isprintable():
            if self.editor.selection_present():
                self.editor.delete("sel.first", "sel.last")
            self.editor.insert("insert", char)

    def key(self, key, action, modifiers):
        if not self.accepts_keyboard() or action not in (glfw.PRESS, glfw.REPEAT):
            return False
        if modifiers & glfw.MOD_ALT:
            return False
        editor = self.editor
        if key in (glfw.KEY_ENTER, glfw.KEY_KP_ENTER):
            self.finish()
        elif key == glfw.KEY_ESCAPE:
            self.cancel()
        elif key in (glfw.KEY_BACKSPACE, glfw.KEY_DELETE):
            if editor.selection_present():
                editor.delete("sel.first", "sel.last")
            else:
                index = editor.index("insert")
                if key == glfw.KEY_DELETE:
                    editor.delete(index)
                elif index > 0:
                    editor.delete(index - 1)
        elif key in (glfw.KEY_LEFT, glfw.KEY_RIGHT, glfw.KEY_HOME, glfw.KEY_END):
            index = editor.index("insert")
            target = {glfw.KEY_LEFT: max(0, index - 1), glfw.KEY_RIGHT: index + 1,
                      glfw.KEY_HOME: 0, glfw.KEY_END: "end"}[key]
            editor.selection_clear()
            editor.icursor(target)
        elif key == glfw.KEY_A and modifiers & (glfw.MOD_CONTROL | glfw.MOD_SUPER):
            editor.selection_range(0, "end")
        else:
            return False
        return True

    def pump(self):
        if self.window is not None:
            self.window.update_idletasks()
            self.window.update()

    def layout(self):
        from display_layout import content_rect
        graphics = self.graphics
        left, top = glfw.get_window_pos(graphics.window)
        width, height = glfw.get_window_size(graphics.window)
        fw, fh = glfw.get_framebuffer_size(graphics.window)
        x, y, w, h = content_rect(max(1, fw), max(1, fh), graphics.width, graphics.height)
        return (left + x * width / max(1, fw), top + (fh-y-h) * height / max(1, fh),
                w * width / max(1, fw) / graphics.width,
                h * height / max(1, fh) / graphics.height)

    def close(self):
        if self.window is not None:
            self.window.destroy()
            self.window = None
        self.editor = None
        self.finish_requested = False

    def dismiss(self):
        self.dismissed = self.current
        self.close()
