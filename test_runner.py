import subprocess
import sys
import os

def run_test(script_name, vfs_path=None):
    """Запускает эмулятор с указанным скриптом"""
    cmd = [sys.executable, 'terminal_emulator.py']
    
    if vfs_path:
        cmd.extend(['--vfs-path', vfs_path])
    
    cmd.extend(['--startup-script', script_name])
    
    print(f"Запуск теста: {script_name}")
    print(f"Команда: {' '.join(cmd)}")
    print("-" * 50)
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Ошибка выполнения: {e}")

if __name__ == "__main__":
    # Создаем тестовую VFS директорию
    test_vfs = os.path.join(os.getcwd(), "test_vfs")
    os.makedirs(test_vfs, exist_ok=True)
    
    print("=== ТЕСТИРОВАНИЕ ЭМУЛЯТОРА ===")
    
    # Тест 1: Базовый функционал
    run_test("script1.py")
    
    print("\n" + "="*50 + "\n")
    
    # Тест 2: С указанием VFS пути
    run_test("script2.py", test_vfs)
    
    print("\nВсе тесты завершены!")