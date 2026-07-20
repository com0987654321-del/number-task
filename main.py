import random
import time
import json
import os

# Имя файла для сохранения состояния игры и статистики
SAVE_FILE = "game_save.json"

def load_game_data():
    """
    Загружает данные о сохраненной игре и статистике из JSON файла.
    Если файл отсутствует или поврежден, возвращает пустую структуру данных.
    """
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, PermissionError):
            pass
    return {"current_game": None, "history": []}

def save_game_data(data):
    """
    Сохраняет переданные данные (текущая сессия и история) в файл JSON.
    """
    try:
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except PermissionError:
        print("Предупреждение: Не удалось сохранить данные на диск из-за ограничений прав доступа.")

def print_instructions():
    """
    Выводит на экран подробные правила игры, доступные команды и особенности интерфейса.
    """
    print("\n" + "="*50)
    print("ИНСТРУКЦИЯ ПО ИГРЕ 'УГАДАЙ ЧИСЛО'")
    print("="*50)
    print("1. Компьютер загадывает случайное целое число в выбранном диапазоне.")
    print("2. Ваша цель — угадать его за отведенное количество попыток.")
    print("3. После каждой попытки вам будет предложена подсказка (больше/меньше).")
    print("4. В середине игры вы получите ценную подсказку с точным диапазоном.")
    print("5. Специальные команды во время ввода числа:")
    print("   • 'save' — сохранить текущую игру и выйти.")
    print("   • 'exit' — завершить игру без сохранения.")
    print("="*50 + "\n")

def show_statistics(history):
    """
    Отображает накопленную статистику прошлых игр на основе переданной истории.
    """
    if not history:
        print("Статистика прошлых игр пока пуста.")
        return
        
    print("\n" + "-"*30)
    print("СТАТИСТИКА ПРОШЛЫХ ИГР")
    print("-"*30)
    print(f"Всего сыграно раундов: {len(history)}")
    
    wins = sum(1 for game in history if game["result"] == "win")
    print(f"Побед: {wins} | Поражений: {len(history) - wins}")
    
    win_attempts = [game["attempts"] for game in history if game["result"] == "win"]
    if win_attempts:
        avg_attempts = sum(win_attempts) / len(win_attempts)
        print(f"Среднее число попыток при победе: {avg_attempts:.1f}")
        
    total_time = sum(game["time_spent"] for game in history)
    print(f"Общее время в игре: {total_time:.1f} сек.")
    print("-"*30 + "\n")

def select_difficulty():
    """
    Реализует адаптивность и расширяемость: позволяет пользователю выбрать 
    уровень сложности, настраивая диапазон чисел и лимит попыток.
    """
    print("Выберите уровень сложности:")
    print("1. Легкий   (Диапазон: 1-50,   Попыток: 6)")
    print("2. Средний  (Диапазон: 1-100,  Попыток: 7)")
    print("3. Сложный  (Диапазон: 1-500,  Попыток: 9)")
    print("4. Эксперт  (Диапазон: 1-1000, Попыток: 10)")
    
    while True:
        choice = input("Введите номер уровня (1-4): ").strip()
        if choice == '1':
            return 1, 50, 6
        elif choice == '2':
            return 1, 100, 7
        elif choice == '3':
            return 1, 500, 9
        elif choice == '4':
            return 1, 1000, 10
        print("Неверный выбор. Пожалуйста, введите цифру от 1 до 4.")

def play_round(data, resumed_state=None):
    """
    Основной игровой процесс одного раунда. Поддерживает как новую игру, 
    так и возобновление из сохраненного состояния.
    """
    if resumed_state:
        print("\n--- Возобновление сохраненной игры! ---")
        secret_number = resumed_state["secret_number"]
        min_num = resumed_state["min_num"]
        max_num = resumed_state["max_num"]
        attempts_limit = resumed_state["attempts_limit"]
        start_attempt = resumed_state["current_attempt"]
        accumulated_time = resumed_state["time_spent"]
    else:
        min_num, max_num, attempts_limit = select_difficulty()
        secret_number = random.randint(min_num, max_num)
        start_attempt = 1
        accumulated_time = 0.0
        print(f"\nЯ загадал число от {min_num} до {max_num}.")
        print(f"У вас есть {attempts_limit} попыток, чтобы угадать его.")

    start_time = time.time()
    mid_hint_attempt = (attempts_limit // 2) + 1  # Порог активации подсказки диапазона

    for attempt in range(start_attempt, attempts_limit + 1):
        # Автоматическая подсказка диапазона в середине игры
        if attempt == mid_hint_attempt:
            low_bound = max(min_num, secret_number - random.randint(5, 15))
            high_bound = min(max_num, secret_number + random.randint(5, 15))
            print(f"\nВнимание, подсказка! Загаданное число находится в диапазоне от {low_bound} до {high_bound}.")

        while True:
            user_input = input(f"\nПопытка {attempt}/{attempts_limit}. Введите число (или 'save'/'exit'): ").strip().lower()
            
            if user_input == 'save':
                time_spent = accumulated_time + (time.time() - start_time)
                data["current_game"] = {
                    "secret_number": secret_number,
                    "min_num": min_num,
                    "max_num": max_num,
                    "attempts_limit": attempts_limit,
                    "current_attempt": attempt,
                    "time_spent": time_spent
                }
                save_game_data(data)
                print("Игра успешно сохранена! Вы можете возобновить её при следующем запуске.")
                return False  # Сигнал прерывания игры
                
            if user_input == 'exit':
                print("Выход из текущего раунда без сохранения.")
                return True

            # Валидация ввода и обработка ошибок (пустой ввод, буквы, значения вне диапазона)
            try:
                guess = int(user_input)
                if guess < min_num or guess > max_num:
                    print(f"Ошибка: Число должно быть строго в диапазоне от {min_num} до {max_num}!")
                    continue
                break  # Ввод корректен, выходим из цикла валидации
            except ValueError:
                print("Ошибка: Введите корректное целое число или команду 'save'/'exit'.")

        if guess < secret_number:
            print("Слишком маленькое число!")
        elif guess > secret_number:
            print("Слишком большое число!")
        else:
            time_spent = accumulated_time + (time.time() - start_time)
            print(f"Поздравляю! Вы угадали число {secret_number} за {attempt} попыток!")
            print(f"Время раунда: {time_spent:.1f} сек.")
            
            # Сохранение результатов в историю
            data["history"].append({
                "result": "win",
                "attempts": attempt,
                "time_spent": time_spent
            })
            data["current_game"] = None
            save_game_data(data)
            return True

    # Если цикл завершился, значит попытки исчерпаны
    time_spent = accumulated_time + (time.time() - start_time)
    print(f"\nПопытки закончились. Я загадал число {secret_number}.")
    
    data["history"].append({
        "result": "lose",
        "attempts": attempts_limit,
        "time_spent": time_spent
    })
    data["current_game"] = None
    save_game_data(data)
    return True

def main():
    print("Приветствуем в игре 'Угадай число'!")
    print_instructions()
    
    data = load_game_data()
    
    # Проверка наличия сохраненной сессии
    if data.get("current_game"):
        print("Обнаружена незавершенная игра.")
        choice = input("Хотите продолжить прошлую игру? (да/нет): ").strip().lower()
        if choice in ['да', 'д', 'yes', 'y']:
            resumed = data["current_game"]
            should_continue = play_round(data, resumed_state=resumed)
            if not should_continue:
                return  # Завершение программы, если пользователь снова выбрал 'save'
        else:
            # Если пользователь отказался, сбрасываем сохранение
            data["current_game"] = None
            save_game_data(data)

    while True:
        should_continue = play_round(data)
        if not should_continue:
            break  # Выход, если игра была сохранена внутри раунда
            
        show_statistics(data["history"])
        
        choice = input("Хотите сыграть еще раз? (да/нет): ").strip().lower()
        if choice not in ['да', 'д', 'yes', 'y']:
            print("\nСпасибо за игру! До свидания!")
            break

if __name__ == "__main__":
    main()
