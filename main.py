from tkinter import *
from tkinter import scrolledtext
import os
import platform
import re
import sys
import argparse
import time

class TerminalEmulator:
    def __init__(self, master, vfs_path=None, startup_script=None):
        self.master = master
        self.username = os.getlogin()
        self.hostname = platform.node()
        self.current_dir = os.getcwd()
        
        # Параметры конфигурации
        self.vfs_path = vfs_path or os.getcwd()
        self.startup_script = startup_script
        
        # Отладочный вывод параметров
        self.debug_output = []
        self.debug_output.append(f"=== ДЕБАГ: Параметры эмулятора ===")
        self.debug_output.append(f"VFS путь: {self.vfs_path}")
        self.debug_output.append(f"Стартовый скрипт: {self.startup_script}")
        self.debug_output.append(f"Текущая директория: {self.current_dir}")
        self.debug_output.append(f"Пользователь: {self.username}@{self.hostname}")
        self.debug_output.append("=" * 40)
        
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
        
        # Вывод отладочной информации
        self.display_debug_info()
        
        # Запуск стартового скрипта если указан
        if self.startup_script:
            self.execute_startup_script()
        else:
            self.display_prompt()
            
        self.text_area.focus()
    
    def display_debug_info(self):
        """Выводит отладочную информацию при запуске"""
        for line in self.debug_output:
            self.text_area.insert(END, f"# {line}\n")
        self.text_area.insert(END, "\n")
    
    def execute_startup_script(self):
        """Выполняет стартовый скрипт"""
        self.text_area.insert(END, f"# Выполнение стартового скрипта: {self.startup_script}\n\n")
        
        try:
            with open(self.startup_script, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                
                # Пропускаем пустые строки и комментарии
                if not line or line.startswith('#'):
                    continue
                    
                # Имитируем ввод команды пользователем
                self.text_area.insert(END, f"[{self.username}@{self.hostname} {os.path.basename(self.current_dir)}]$ {line}\n")
                self.text_area.see(END)
                self.master.update()
                
                # Небольшая задержка для имитации ввода
                time.sleep(0.5)
                
                # Обрабатываем команду
                self.process_command(line, show_parsing=False)
                
                # Небольшая пауза между командами
                time.sleep(0.3)
                
        except FileNotFoundError:
            self.text_area.insert(END, f"# ОШИБКА: Скрипт '{self.startup_script}' не найден\n")
        except Exception as e:
            self.text_area.insert(END, f"# ОШИБКА выполнения скрипта: {e}\n")
        
        self.text_area.insert(END, f"\n# Выполнение скрипта завершено\n\n")
        self.display_prompt()
        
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
        
    def process_command(self, command, show_parsing=True):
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
                
        elif cmd_name == 'debug':
            self.text_area.insert(END, f"\n=== Отладочная информация ===")
            for line in self.debug_output:
                self.text_area.insert(END, f"\n{line}")
            self.text_area.insert(END, f"\nVFS путь: {self.vfs_path}")
            self.text_area.insert(END, f"\nТекущий скрипт: {self.startup_script}")
                
        else:
            self.text_area.insert(END, f"\nОшибка: команда '{command}' не найдена")
        
        # Демонстрация работы парсера
        if show_parsing and command != parsed_command:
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


def parse_arguments():
    """Парсит аргументы командной строки"""
    parser = argparse.ArgumentParser(description='Терминальный эмулятор')
    parser.add_argument('--vfs-path', type=str, help='Путь к физическому расположению VFS')
    parser.add_argument('--startup-script', type=str, help='Путь к стартовому скрипту')
    
    return parser.parse_args()


def main():
    # Парсим аргументы командной строки
    args = parse_arguments()
    
    root = Tk()
    app = TerminalEmulator(
        root, 
        vfs_path=args.vfs_path,
        startup_script=args.startup_script
    )
    root.mainloop()


if __name__ == '__main__':
    main()