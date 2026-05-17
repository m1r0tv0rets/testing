import sys
import subprocess
import platform
import webbrowser
import urllib.request
import os
import tkinter.messagebox as msgbox

def check_python():
    try:
        subprocess.run([sys.executable, "--version"], capture_output=True, check=True)
        return True
    except:
        return False

def install_python(shell_widget):
    if platform.system() != "Windows":
        msgbox.showinfo("Установка", "Автоустановка только для Windows. Скачайте с python.org")
        webbrowser.open("https://www.python.org/downloads/")
        return
    url = "https://www.python.org/ftp/python/3.12.2/python-3.12.2-amd64.exe"
    installer = os.path.join(os.environ['TEMP'], "python_installer.exe")
    shell_widget.insert(tk.END, "\nЗагрузка Python...\n")
    def report(block, size, total):
        percent = int(block*size*100/total)
        shell_widget.insert(tk.END, f"\rЗагрузка: {percent}%")
        shell_widget.see(tk.END)
        shell_widget.update_idletasks()
    try:
        urllib.request.urlretrieve(url, installer, reporthook=report)
        shell_widget.insert(tk.END, "\nУстановка Python (тихо)...\n")
        subprocess.run([installer, "/quiet", "InstallAllUsers=1", "PrependPath=1"], check=True)
        shell_widget.insert(tk.END, "Python установлен!\n")
        os.remove(installer)
        msgbox.showinfo("Успех", "Python установлен. Перезапустите IDE.")
        return True
    except Exception as e:
        shell_widget.insert(tk.END, f"Ошибка: {e}\n")
        msgbox.showerror("Ошибка", "Не удалось установить Python.\nУстановите вручную.")
        return False

def open_terminal():
    if platform.system() == "Windows":
        subprocess.Popen("start cmd /k python", shell=True)
    else:
        subprocess.Popen(["x-terminal-emulator", "-e", "python"])

def manage_pip():
    subprocess.Popen([sys.executable, "-m", "pip", "list"])