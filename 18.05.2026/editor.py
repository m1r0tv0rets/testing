import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import os
from syntax import RainbowSyntax

class EditorNotebook:
    def __init__(self, parent):
        self.parent = parent
        self.notebook = ttk.Notebook(parent)
        self.tabs = {}  # tab_id -> {'widget': Text, 'filename': str}
        self.current = None

    def get_frame(self):
        return self.notebook

    def new_file(self):
        text = scrolledtext.ScrolledText(self.notebook, wrap=tk.WORD, undo=True, font=('Courier', 10))
        text.pack(fill=tk.BOTH, expand=True)
        tab_id = self.notebook.add(text, text="<безымянный>")
        self.tabs[tab_id] = {'widget': text, 'filename': None}
        self.notebook.select(tab_id)
        self.current = text
        text.bind("<<Modified>>", lambda e: self._on_modified(tab_id))
        RainbowSyntax(text)
        return text

    def _on_modified(self, tab_id):
        curr = self.notebook.tab(tab_id, 'text')
        if not curr.endswith('*'):
            self.notebook.tab(tab_id, text=curr + '*')

    def close_current(self):
        cur = self.notebook.select()
        if cur:
            if self.notebook.tab(cur, 'text').endswith('*'):
                if not messagebox.askyesno("Не сохранено", "Файл изменён. Закрыть без сохранения?"):
                    return
            self.notebook.forget(cur)
            if cur in self.tabs:
                del self.tabs[cur]
            if not self.tabs:
                self.new_file()
            else:
                self.current = self.tabs[self.notebook.select()]['widget']

    def get_current_editor(self):
        cur = self.notebook.select()
        if cur and cur in self.tabs:
            return self.tabs[cur]['widget']
        return None

    def open_file(self, fname):
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()
        text = scrolledtext.ScrolledText(self.notebook, wrap=tk.WORD, undo=True, font=('Courier', 10))
        text.insert(tk.END, content)
        text.pack(fill=tk.BOTH, expand=True)
        tab_id = self.notebook.add(text, text=os.path.basename(fname))
        self.tabs[tab_id] = {'widget': text, 'filename': fname}
        self.notebook.select(tab_id)
        self.current = text
        RainbowSyntax(text)
        return text

    def save_current(self):
        ed = self.get_current_editor()
        if not ed:
            return
        cur = self.notebook.select()
        fname = self.tabs[cur]['filename']
        if fname:
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(ed.get('1.0', tk.END))
            self.notebook.tab(cur, text=os.path.basename(fname))
        else:
            self.save_current_as()

    def save_current_as(self):
        ed = self.get_current_editor()
        if not ed:
            return
        fname = filedialog.asksaveasfilename(defaultextension='.py')
        if fname:
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(ed.get('1.0', tk.END))
            cur = self.notebook.select()
            self.tabs[cur]['filename'] = fname
            self.notebook.tab(cur, text=os.path.basename(fname))

    def undo(self):
        ed = self.get_current_editor()
        if ed:
            try:
                ed.edit_undo()
            except: pass
    def cut(self):
        ed = self.get_current_editor()
        if ed: ed.event_generate("<<Cut>>")
    def copy(self):
        ed = self.get_current_editor()
        if ed: ed.event_generate("<<Copy>>")
    def paste(self):
        ed = self.get_current_editor()
        if ed: ed.event_generate("<<Paste>>")
    def comment_lines(self):
        ed = self.get_current_editor()
        if ed:
            try:
                start = ed.index(tk.SEL_FIRST)
                end = ed.index(tk.SEL_LAST)
                lines = ed.get(start, end).splitlines()
                new = ['#' + l for l in lines]
                ed.delete(start, end)
                ed.insert(start, '\n'.join(new))
            except: pass
    def insert_triple_quotes(self):
        ed = self.get_current_editor()
        if ed:
            ed.insert(tk.INSERT, '"""\n\n"""')