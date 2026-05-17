import os
import venv
import subprocess
import sys
from pathlib import Path
import tkinter.filedialog as filedialog
import tkinter.messagebox as msgbox

class ProjectManager:
    def __init__(self, editor, shell):
        self.editor = editor
        self.shell = shell
        self.current_project = None
        self.env = None

    def create_project(self):
        folder = filedialog.askdirectory(title="Папка проекта")
        if folder:
            self.current_project = folder
            self.env = ProjectEnv(folder)
            if self.env.create():
                self.shell.write(f"Виртуальное окружение создано: {folder}/venv\n")
            self.env.activate()
            self.shell.write(f"Проект активирован: {folder}\n")
            main_file = os.path.join(folder, "main.py")
            if not os.path.exists(main_file):
                with open(main_file, 'w', encoding='utf-8') as f:
                    f.write("# Главный файл проекта\nprint('Hello from project!')\n")
                self.editor.open_file(main_file)

    def open_project(self):
        folder = filedialog.askdirectory(title="Папка проекта")
        if folder and os.path.exists(os.path.join(folder, "venv")):
            self.current_project = folder
            self.env = ProjectEnv(folder)
            self.env.activate()
            self.shell.write(f"Проект открыт: {folder}\n")
            for f in os.listdir(folder):
                if f.endswith('.py'):
                    self.editor.open_file(os.path.join(folder, f))

class ProjectEnv:
    def __init__(self, path):
        self.path = Path(path)
        self.venv = self.path / 'venv'
    def create(self):
        if not self.venv.exists():
            venv.create(self.venv, with_pip=True)
            return True
        return False
    def activate(self):
        if self.venv.exists():
            if sys.platform == 'win32':
                self.python = self.venv / 'Scripts' / 'python.exe'
                self.pip = self.venv / 'Scripts' / 'pip.exe'
            else:
                self.python = self.venv / 'bin' / 'python'
                self.pip = self.venv / 'bin' / 'pip'
            return True
        return False