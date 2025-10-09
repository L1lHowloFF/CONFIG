from tkinter import *
from tkinter import scrolledtext
import os
import platform
import re

class TerminalEmulator:
    def __init__(self, master):
        self.master = master
        self.username = os.getlogin()
        self.hostname = platform.node()
        self.current_dir = os.getcwd()
        
        # Настройка окна
        master.title(f"Эмулятор - [{self.username}@{self.hostname}]")
        master.geometry('800x600')
        master.configure(bg='black')
        
        # Текстовая область
        self.text_area = scrolledtext.ScrolledText(
            master, 
            bg='black', 
            fg='white',
            font=('Courier New', 12),
            insertbackground='white'
        )
        self.text_area.pack(fill=BOTH, expand=True, padx=5, pady=5)
        self.text_area.bind('<Return>', self.execute_command)
        
        # Начальное приглашение
        self.display_prompt()
        self.text_area.focus()
        
    def display_prompt(self):
        """Отображает приглашение командной строки"""
        dir_name = os.path.basename(self.current_dir)
        prompt = f"[{self.username}@{self.hostname} {dir_name}]$ "
        self.text_area.insert(END, prompt)
        self.text_area.mark_set(INSERT, END)
        self.text_area.see(END)
        
    def execute_command(self, event):
        """Обрабатывает ввод команды"""
        # Получаем текущую строку
        current_line = self.text_area.get("insert linestart", "insert lineend")
        
        # Извлекаем команду (после знака $)
        if '$ ' in current_line:
            command = current_line.split('$ ')[1].strip()
        else:
            command = current_line.strip()
        
        # Обрабатываем команду если она не пустая
        if command:
            self.process_command(command)
        
        # Новое приглашение
        self.text_area.insert(END, "\n")
        self.display_prompt()
        
        return "break"  # Предотвращаем стандартный перенос строки
        
    def process_command(self, command):
        """Обрабатывает команды"""
        # Парсим переменные окружения
        parser = EnvironmentParser()
        parsed_command = parser.parse(command)
        
        parts = command.strip().split()
        if not parts:
            return
            
        cmd_name = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Обработка команд
        if cmd_name == 'exit':
            self.master.quit()
            
        elif cmd_name == 'ls':
            self.text_area.insert(END, f"\nкоманда 'ls' с аргументами: {args}")
            
        elif cmd_name == 'cd':
            if args:
                self.text_area.insert(END, f"\nкоманда 'cd' с аргументом: {args[0]}")
            else:
                self.text_area.insert(END, f"\nкоманда 'cd' без аргументов")
                
        else:
            self.text_area.insert(END, f"\nОшибка: команда '{command}' не найдена")
        
        # Демонстрация работы парсера
        if command != parsed_command:
            self.text_area.insert(END, f"\n# Парсер раскрыл переменные: '{command}' -> '{parsed_command}'")


class EnvironmentParser:
    """Парсер для раскрытия переменных окружения"""
    
    def parse(self, command):
        """Заменяет переменные вида $VAR на их значения из окружения"""
        def replace_match(match):
            var_name = match.group(1)
            return os.getenv(var_name, f'${var_name}')
        
        # Ищем переменные вида $VAR
        return re.sub(r'\$([A-Za-z_][A-Za-z0-9_]*)', replace_match, command)


def main():
    root = Tk()
    app = TerminalEmulator(root)
    root.mainloop()


if __name__ == '__main__':
    main()
