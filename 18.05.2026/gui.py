import tkinter as tk
from tkinter import ttk
import sys
import os
sys.path.append(os.path.dirname(__file__))

from editor import EditorNotebook
from shell import Shell
from panels import RightPanels
from project import ProjectManager
import utils

class LazuritIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("Lazurit IDE")
        self.root.geometry("1200x700")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Компоненты
        self.editor = None
        self.shell = None
        self.panels = None
        self.project = None

        self._build_menu()
        self._build_toolbar()
        self._build_main_area()
        self._build_shell()
        self._build_panels()

        self.project = ProjectManager(self.editor, self.shell)
        self._bind_shortcuts()
        self.editor.new_file()
        self._redirect_output()
        self._periodic_updates()

    def _build_menu(self):
        menubar = tk.Menu(self.root)
        # Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Новый", accelerator="Ctrl+N", command=self.editor.new_file)
        file_menu.add_command(label="Открыть...", accelerator="Ctrl+O", command=self.editor.open_file_dialog)
        file_menu.add_command(label="Сохранить", accelerator="Ctrl+S", command=self.editor.save_current)
        file_menu.add_command(label="Сохранить как...", accelerator="Ctrl+Shift+S", command=self.editor.save_current_as)
        file_menu.add_separator()
        file_menu.add_command(label="Создать проект", command=self.project.create_project)
        file_menu.add_command(label="Открыть проект", command=self.project.open_project)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self._on_close)
        menubar.add_cascade(label="Файл", menu=file_menu)
        # Правка
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Отменить", accelerator="Ctrl+Z", command=self.editor.undo)
        edit_menu.add_command(label="Вырезать", accelerator="Ctrl+X", command=self.editor.cut)
        edit_menu.add_command(label="Копировать", accelerator="Ctrl+C", command=self.editor.copy)
        edit_menu.add_command(label="Вставить", accelerator="Ctrl+V", command=self.editor.paste)
        edit_menu.add_separator()
        edit_menu.add_command(label="Закомментировать", accelerator="Ctrl+/", command=self.editor.comment_lines)
        edit_menu.add_command(label="Вставить \"\"\"", command=self.editor.insert_triple_quotes)
        menubar.add_cascade(label="Правка", menu=edit_menu)
        # Выполнить
        run_menu = tk.Menu(menubar, tearoff=0)
        run_menu.add_command(label="Запустить (F5)", command=self.run_program)
        run_menu.add_command(label="Отладка (F6)", command=self.debug_program)
        run_menu.add_command(label="Остановить (Ctrl+C)", command=self.interrupt)
        menubar.add_cascade(label="Выполнить", menu=run_menu)
        # Инструменты
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Управление pip", command=utils.manage_pip)
        if not utils.check_python():
            tools_menu.add_command(label="Установить Python", command=lambda: utils.install_python(self.shell.text))
        tools_menu.add_command(label="Терминал Python", command=utils.open_terminal)
        tools_menu.add_command(label="Настройки", command=lambda: tk.messagebox.showinfo("Настройки", "Пока пусто"))
        menubar.add_cascade(label="Инструменты", menu=tools_menu)
        # Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._about)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        self.root.config(menu=menubar)

    def _build_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=2, pady=2)
        btns = [
            ('📄', self.editor.new_file), ('📂', self.editor.open_file_dialog), ('💾', self.editor.save_current),
            ('↩️', self.editor.undo), ('#', self.editor.comment_lines), ('"""', self.editor.insert_triple_quotes),
            ('▶', self.run_program), ('🐞', self.debug_program), ('⏹', self.interrupt)
        ]
        for text, cmd in btns:
            btn = ttk.Button(toolbar, text=text, width=3, command=cmd)
            btn.pack(side=tk.LEFT, padx=2)
            if text in ('💾', '"""', '🐞'):
                ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)

    def _build_main_area(self):
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(main_pane)
        tabs_frame = ttk.Frame(left)
        tabs_frame.pack(fill=tk.BOTH, expand=True)
        self.editor = EditorNotebook(tabs_frame)
        self.editor.get_frame().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        close_btn = ttk.Button(tabs_frame, text="✖", width=2, command=self.editor.close_current)
        close_btn.pack(side=tk.RIGHT, padx=2, pady=2)
        main_pane.add(left, weight=3)

        right_frame = ttk.Frame(main_pane)
        self.panels = RightPanels(right_frame, self.editor, self.project)
        self.panels.get_frame().pack(fill=tk.BOTH, expand=True)
        main_pane.add(right_frame, weight=1)

    def _build_shell(self):
        self.shell = Shell(self.root)

    def _build_panels(self):
        pass  # уже созданы в _build_main_area

    def _redirect_output(self):
        import sys
        sys.stdout = self.shell
        sys.stderr = self.shell

    def run_program(self):
        ed = self.editor.get_current_editor()
        if not ed:
            return
        code = ed.get('1.0', tk.END)
        self.shell.write("\n--- RUN ---\n")
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = self.shell
        sys.stderr = self.shell
        try:
            exec(code, {"__name__": "__main__", "__file__": "<editor>"}, self.shell.locals)
        except Exception as e:
            self.shell.write(f"{type(e).__name__}: {e}\n")
            import traceback
            traceback.print_exc(file=self.shell)
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        self.shell.write("--- END ---\n>>> ")

    def debug_program(self):
        ed = self.editor.get_current_editor()
        if ed:
            code = ed.get('1.0', tk.END)
            self.shell.write("\n--- DEBUG (pdb) ---\n")
            try:
                import pdb
                pdb.run(code)
            except Exception as e:
                self.shell.write(f"Ошибка отладки: {e}\n")
            self.shell.write("--- END DEBUG ---\n>>> ")

    def interrupt(self):
        self.shell.write("\nKeyboardInterrupt\n>>> ")

    def _periodic_updates(self):
        if self.panels:
            self.panels.update_variables()
            self.panels.update_tree()
        self.root.after(2000, self._periodic_updates)

    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.editor.new_file())
        self.root.bind("<Control-o>", lambda e: self.editor.open_file_dialog())
        self.root.bind("<Control-s>", lambda e: self.editor.save_current())
        self.root.bind("<Control-z>", lambda e: self.editor.undo())
        self.root.bind("<Control-x>", lambda e: self.editor.cut())
        self.root.bind("<Control-c>", lambda e: self.editor.copy())
        self.root.bind("<Control-v>", lambda e: self.editor.paste())
        self.root.bind("<Control-slash>", lambda e: self.editor.comment_lines())
        self.root.bind("<F5>", lambda e: self.run_program())
        self.root.bind("<F6>", lambda e: self.debug_program())

    def _about(self):
        tk.messagebox.showinfo("О программе", "Lazurit IDE v3.0\nПодсветка радугой (без жёлтого)\nПроекты с venv\nУстановка Python")

    def _on_close(self):
        if self.panels:
            self.panels.save_notes()
        self.root.destroy()