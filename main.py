import tkinter as tk
from tkinter import messagebox
import requests
import json

# --- Функции для работы с избранным ---

def load_favorites():
    """Загружает список избранных пользователей из файла JSON."""
    try:
        with open('favorites.json', 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_favorites(favorites):
    """Сохраняет список избранных пользователей в файл JSON."""
    with open('favorites.json', 'w') as f:
        json.dump(favorites, f, indent=2)

# --- Функции для работы с API и GUI ---

def search_user():
    """Выполняет поиск пользователя по введённому логину."""
    username = entry_search.get().strip()
    
    if not username:
        messagebox.showwarning("Ошибка", "Поле поиска не должно быть пустым!")
        return

    try:
        response = requests.get(f"https://api.github.com/users/{username}")
        response.raise_for_status()  # Вызовет исключение при ошибке 4xx/5xx
        user_data = response.json()
        display_user(user_data)
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Ошибка", "Пользователь не найден или ошибка сети.")

def display_user(user_data):
    """Отображает информацию о пользователе в текстовом поле."""
    result_text.delete(1.0, tk.END)
    
    # Извлекаем данные из ответа API
    login = user_data.get('login', 'Неизвестно')
    name = user_data.get('name', 'Нет имени')
    url = user_data.get('html_url', '')
    followers = user_data.get('followers', 'Нет данных')
    following = user_data.get('following', 'Нет данных')
    
    # Выводим информацию
    result_text.insert(tk.END, f"Имя: {name}\n")
    result_text.insert(tk.END, f"Логин: {login}\n")
    result_text.insert(tk.END, f"Профиль: {url}\n")
    result_text.insert(tk.END, f"Подписчики: {followers}\n")
    result_text.insert(tk.END, f"Подписки: {following}\n")
    
    # Настраиваем кнопку "Избранное"
    if login not in favorites:
        btn_fav.config(
            text="Добавить в избранное",
            command=lambda: add_to_favorites(login),
            state=tk.NORMAL
        )
    else:
        btn_fav.config(
            text="Уже в избранном",
            state=tk.DISABLED
        )

def add_to_favorites(username):
    """Добавляет пользователя в список избранных."""
    if username not in favorites:
        favorites.append(username)
        save_favorites(favorites)
        messagebox.showinfo("Успех", f"Пользователь {username} добавлен в избранное!")
        btn_fav.config(text="Уже в избранном", state=tk.DISABLED)

# --- Инициализация приложения ---

# Загружаем избранных при запуске
favorites = load_favorites()

# Создаём главное окно
root = tk.Tk()
root.title("GitHub User Finder")
root.geometry("450x450")
root.resizable(False, False)

# Поле ввода и кнопка поиска
entry_search = tk.Entry(root, width=40, font=("Arial", 12))
entry_search.pack(pady=10)

btn_search = tk.Button(root, text="Поиск", font=("Arial", 12), command=search_user)
btn_search.pack(pady=5)

# Кнопка избранного (изначально скрыта/неактивна)
btn_fav = tk.Button(root, text="", font=("Arial", 12), state=tk.DISABLED)
btn_fav.pack(pady=5)

# Текстовое поле для вывода информации о пользователе
result_text = tk.Text(root, height=10, width=50, font=("Courier New", 10), wrap=tk.WORD)
result_text.pack(pady=10)

# Запуск главного цикла приложения
root.mainloop()
