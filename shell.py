import tkinter as tk
from tkinter import ttk, scrolledtext
import sys
import traceback

class Shell:
    def __init__(self, parent):
        self.frame = ttk.LabelFrame(parent, text="Оболочка")
        self.frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        top = ttk.Frame(self.frame)
        top.pack(fill=tk.X, padx=2, pady=2)
        tk.Label(top, text="Python Shell").pack(side=tk.LEFT)
        clear_btn = ttk.Button(top, text="✖", width=2, command=self.clear)
        clear_btn.pack(side=tk.RIGHT)

        self.text = scrolledtext.ScrolledText(self.frame, wrap=tk.WORD, height=12, font=('Courier', 10))
        self.text.pack(fill=tk.BOTH, expand=True)
        self.text.insert(tk.END, f"Python {sys.version.split()[0]}\n>>> ")
        self.text.mark_set("prompt", "insert-1c")
        self.text.mark_gravity("prompt", tk.LEFT)
        self.text.bind("<Return>", self.execute)

        self.locals = {"__name__": "__console__"}

    def execute(self, event):
        start = self.text.index("prompt")
        end = self.text.index("end-1c")
        cmd = self.text.get(start, end).strip()
        if cmd:
            self.text.insert(tk.END, f"\n{cmd}")
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            sys.stdout = self
            sys.stderr = self
            try:
                exec(cmd, self.locals, self.locals)
            except Exception as e:
                self.text.insert(tk.END, f"\n{type(e).__name__}: {e}")
                traceback.print_exc(file=self.text)
            finally:
                sys.stdout = old_stdout
                sys.stderr = old_stderr
            self.text.insert(tk.END, "\n>>> ")
        else:
            self.text.insert(tk.END, "\n>>> ")
        self.text.mark_set("prompt", "end-2c")
        self.text.see(tk.END)
        return "break"

    def write(self, text):
        self.text.insert(tk.END, text)
        self.text.see(tk.END)

    def flush(self):
        pass

    def clear(self):
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, ">>> ")
        self.text.mark_set("prompt", "end-2c")