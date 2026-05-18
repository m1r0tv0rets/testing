import tkinter as tk
from tkinter import ttk, scrolledtext
import ast
import os
import pickle

class RightPanels:
    def __init__(self, parent, editor_notebook, project_manager):
        self.notebook = ttk.Notebook(parent)
        self.editor = editor_notebook
        self.project = project_manager
        self.notes_file = "notes.pkl"

        # Переменные (AST)
        var_frame = ttk.Frame(self.notebook)
        self.vars_text = scrolledtext.ScrolledText(var_frame, wrap=tk.WORD, height=10)
        self.vars_text.pack(fill=tk.BOTH, expand=True)
        self.notebook.add(var_frame, text="Переменные")

        # Дерево проекта
        tree_frame = ttk.Frame(self.notebook)
        self.tree_text = scrolledtext.ScrolledText(tree_frame, wrap=tk.WORD, height=10)
        self.tree_text.pack(fill=tk.BOTH, expand=True)
        self.notebook.add(tree_frame, text="Дерево проекта")

        # Заметки
        notes_frame = ttk.Frame(self.notebook)
        notes_tool = ttk.Frame(notes_frame)
        notes_tool.pack(fill=tk.X, padx=2, pady=2)
        ttk.Label(notes_tool, text="Заметки").pack(side=tk.LEFT)
        clear_btn = ttk.Button(notes_tool, text="✖", width=2, command=self.clear_notes)
        clear_btn.pack(side=tk.RIGHT)
        self.notes = scrolledtext.ScrolledText(notes_frame, wrap=tk.WORD, height=10)
        self.notes.pack(fill=tk.BOTH, expand=True)
        self.notebook.add(notes_frame, text="Заметки")
        self.load_notes()

        # Ассистент DeepSeek
        assist_frame = ttk.Frame(self.notebook)
        assist_tool = ttk.Frame(assist_frame)
        assist_tool.pack(fill=tk.X, padx=2, pady=2)
        ttk.Label(assist_tool, text="DeepSeek").pack(side=tk.LEFT)
        import webbrowser
        web_btn = ttk.Button(assist_tool, text="Открыть сайт", command=lambda: webbrowser.open("https://www.deepseek.com/"))
        web_btn.pack(side=tk.RIGHT, padx=2)
        self.assist = scrolledtext.ScrolledText(assist_frame, wrap=tk.WORD, height=10)
        self.assist.pack(fill=tk.BOTH, expand=True)
        self.assist.insert(tk.END, "Нажмите 'Открыть сайт' для входа в DeepSeek.\n")
        self.notebook.add(assist_frame, text="Ассистент")

    def get_frame(self):
        return self.notebook

    def update_variables(self):
        ed = self.editor.get_current_editor()
        if not ed:
            return
        code = ed.get('1.0', tk.END)
        try:
            tree = ast.parse(code)
            vars_set = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                    vars_set.add(node.id)
                elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    vars_set.add(node.name)
            self.vars_text.delete('1.0', tk.END)
            for v in sorted(vars_set):
                self.vars_text.insert(tk.END, v + '\n')
        except:
            self.vars_text.delete('1.0', tk.END)
            self.vars_text.insert(tk.END, "Ошибка парсинга")

    def update_tree(self):
        ed = self.editor.get_current_editor()
        if not ed:
            self.tree_text.delete('1.0', tk.END)
            self.tree_text.insert(tk.END, "Нет активного файла")
            return
        code = ed.get('1.0', tk.END)
        imports = []
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        imports.append(a.name)
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ''
                    for a in node.names:
                        imports.append(f'{mod}.{a.name}')
            self.tree_text.delete('1.0', tk.END)
            self.tree_text.insert(tk.END, "Импорты:\n")
            for im in imports:
                self.tree_text.insert(tk.END, f"  {im}\n")
            if self.project.current_project:
                cur_tab = self.editor.notebook.select()
                if cur_tab in self.editor.tabs:
                    cur_file = self.editor.tabs[cur_tab]['filename']
                    if cur_file:
                        folder = os.path.dirname(cur_file)
                        self.tree_text.insert(tk.END, "\nФайлы проекта:\n")
                        for f in os.listdir(folder):
                            if f.endswith('.py') and f != os.path.basename(cur_file):
                                self.tree_text.insert(tk.END, f"  {f}\n")
        except:
            self.tree_text.delete('1.0', tk.END)
            self.tree_text.insert(tk.END, "Ошибка парсинга")

    def load_notes(self):
        if os.path.exists(self.notes_file):
            try:
                with open(self.notes_file, 'rb') as f:
                    data = pickle.load(f)
                    self.notes.delete('1.0', tk.END)
                    self.notes.insert(tk.END, data)
            except: pass

    def save_notes(self):
        with open(self.notes_file, 'wb') as f:
            pickle.dump(self.notes.get('1.0', tk.END), f)

    def clear_notes(self):
        self.notes.delete('1.0', tk.END)
        self.save_notes()