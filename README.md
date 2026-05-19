# Company_web_links
A self-hosted corporate portal with drag-and-drop dashboard, admin panel, multi-user support, and rich branding customization.  
Самодостаточный корпоративный портал с перетаскиваемыми кнопками, панелью администратора, многопользовательским доступом и глубокой настройкой оформления.
---
## English
### Features
- **Interactive dashboard** with draggable buttons (SortableJS), tabs, and grid layout.
- **Admin panel** on a separate port with authentication and role-based access.
- **Multi-user support**: each user has own set of tabs/buttons and visual settings. Admin can create/edit/delete users (passwords stored securely with Werkzeug hashing).
- **Branding & theme**:
  - Company logo and title with configurable position (left, right, above, below logo).
  - Dark / Light themes.
  - Custom background (gradient, pattern, image) and full color customization.
- **Appearance settings**: columns, gap, auto-gap, border radius, button logo scale, drag toggle.
- **Localization**: 6 languages (Russian, English, German, Spanish, French, Chinese) with language switcher on login and admin pages.
- **Import/Export**: share tabs between users via JSON export/import (merges without duplicates).
- **Debug panel** in admin for frontend logs.
### Tech Stack
- **Backend**: Python 3, Flask, Werkzeug security
- **Frontend**: vanilla JavaScript, SortableJS, CSS Glassmorphism design
- **Storage**: JSON files (`users.json`, `passwords.json`, `user_<id>.json` per user, `translations.json`)
### Requirements
- Python 3.8 or higher
- Flask and Werkzeug
### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/Company_web_links.git
   cd Company_web_links

2. Install dependencies:
    
    bash
    
    pip install flask werkzeug
    
3. (Optional) Set environment variables for the default admin account:
    
    bash
    
    # Windows (cmd)
    set ADMIN_USERNAME=admin
    set ADMIN_PASSWORD=admin
    # Linux/macOS
    export ADMIN_USERNAME=admin
    export ADMIN_PASSWORD=admin
    
    These are applied only on first run when `users.json` does not exist. Defaults are `admin` / `admin`.
    
4. Run the application:
    
    bash
    
    python app.py
    
    Two servers will start:
    
    - Frontend dashboard: **[http://127.0.0.1:5000](http://127.0.0.1:5000/)**
        
    - Admin panel: **[http://127.0.0.1:5001](http://127.0.0.1:5001/)**
        

### Usage

- Open the frontend URL (`http://127.0.0.1:5000`). You will be prompted to log in.
    
- Default credentials: **admin / admin** (or your custom env vars).
    
- After login, you see your dashboard with tabs and buttons.
    
- To manage content, open the admin panel (`http://127.0.0.1:5001`).
    
- In the admin panel:
    
    - **Content** tab: add/edit/delete buttons and tabs (inline editing and modals).
        
    - **Design** tab: customize branding, background, colors, appearance, and scale.
        
    - **Users** tab (admin only): create, edit, and delete users.
        
- On the frontend, a hamburger menu (☰) in the top-right corner provides quick links to admin panel, export/import, and logout.
    

### Project Structure

text

Company_web_links/
├── app.py                # Main application (two Flask apps)
├── users.json            # User accounts (id, username, role, language)
├── passwords.json        # Hashed passwords
├── translations.json     # Localization strings
├── user_<id>.json        # Per-user data (tabs, buttons, appearance, branding)
├── static/
│   ├── css/styles.css    # Styles
│   ├── js/main.js        # Frontend logic
│   └── uploads/          # Uploaded logos and background images
└── templates/
    ├── index.html        # Frontend dashboard
    ├── login.html        # Frontend login
    └── admin/
        ├── admin.html    # Admin panel
        └── login.html    # Admin login

### Security

- Passwords are hashed with Werkzeug's `generate_password_hash` and stored separately in `passwords.json`.
    
- Admin-only routes are protected by decorators.
    
- AJAX requests from admin panel include `X-Requested-With` header to properly detect session expiration.
    

### Customization

- All visual settings (background, colors, font, button scale, etc.) are stored per user and can be changed via admin UI.
    
- Language can be switched on the login page or in admin panel; user's preference is saved.
    

### Troubleshooting

- If login fails with `KeyError: 'users'`, delete old `links.json` file (if present) and restart the server to regenerate data files.
    
- Ensure no other service is using ports 5000 and 5001.
    

---

## Русский

### Возможности

- **Интерактивная витрина** с перетаскиваемыми кнопками (SortableJS), вкладками и сеткой.
    
- **Панель администратора** на отдельном порту с аутентификацией и разделением ролей.
    
- **Многопользовательская поддержка**: у каждого пользователя свой набор вкладок/кнопок и настройки оформления. Администратор может создавать/редактировать/удалять пользователей (пароли хранятся в зашифрованном виде с помощью Werkzeug).
    
- **Брендирование и темы**:
    
    - Логотип компании и заголовок с настраиваемым расположением (слева, справа, над, под логотипом).
        
    - Тёмная / светлая темы.
        
    - Настраиваемый фон (градиент, паттерн, изображение) и полная кастомизация цветов.
        
- **Настройки внешнего вида**: колонки, отступы, авто-отступ, радиус скругления, масштаб логотипов кнопок, перетаскивание.
    
- **Локализация**: 6 языков (русский, английский, немецкий, испанский, французский, китайский) с переключением на странице входа и в админке.
    
- **Импорт/Экспорт**: обмен вкладками между пользователями через JSON (слияние без дубликатов).
    
- **Панель отладки** в админке для фронтенд-логов.
    

### Технологии

- **Бэкенд**: Python 3, Flask, Werkzeug security
    
- **Фронтенд**: нативный JavaScript, SortableJS, CSS Glassmorphism
    
- **Хранение**: JSON-файлы (`users.json`, `passwords.json`, `user_<id>.json` на пользователя, `translations.json`)
    

### Требования

- Python 3.8 или выше
    
- Flask и Werkzeug
    

### Установка

1. Клонируйте репозиторий:
    
    bash
    
    git clone https://github.com/your-repo/Company_web_links.git
    cd Company_web_links
    
2. Установите зависимости:
    
    bash
    
    pip install flask werkzeug
    
3. (Опционально) Задайте переменные окружения для учётной записи администратора по умолчанию:
    
    bash
    
    # Windows (cmd)
    set ADMIN_USERNAME=admin
    set ADMIN_PASSWORD=admin
    # Linux/macOS
    export ADMIN_USERNAME=admin
    export ADMIN_PASSWORD=admin
    
    Они применяются только при первом запуске, когда `users.json` отсутствует. По умолчанию `admin` / `admin`.
    
4. Запустите приложение:
    
    bash
    
    python app.py
    
    Запустятся два сервера:
    
    - Витрина: **[http://127.0.0.1:5000](http://127.0.0.1:5000/)**
        
    - Админка: **[http://127.0.0.1:5001](http://127.0.0.1:5001/)**
        

### Использование

- Откройте витрину (`http://127.0.0.1:5000`). Вас попросят войти.
    
- Учётные данные по умолчанию: **admin / admin** (или те, что вы задали в переменных окружения).
    
- После входа вы увидите свою панель с вкладками и кнопками.
    
- Для управления содержимым откройте админку (`http://127.0.0.1:5001`).
    
- В админке:
    
    - Вкладка **Контент**: добавление/редактирование/удаление кнопок и вкладок (встроенное редактирование и модальные окна).
        
    - Вкладка **Оформление**: настройка брендирования, фона, цветов, внешнего вида, масштаба.
        
    - Вкладка **Пользователи** (только для админа): создание, редактирование и удаление пользователей.
        
- На витрине в правом верхнем углу находится значок меню (☰) со ссылками на админку, экспорт/импорт и выход.
    

### Структура проекта

text

Company_web_links/
├── app.py                # Основное приложение (два Flask-приложения)
├── users.json            # Учётные записи пользователей (id, username, role, language)
├── passwords.json        # Хэши паролей
├── translations.json     # Строки локализации
├── user_<id>.json        # Данные конкретного пользователя (вкладки, кнопки, оформление)
├── static/
│   ├── css/styles.css    # Стили
│   ├── js/main.js        # Логика фронтенда
│   └── uploads/          # Загруженные логотипы и фоновые изображения
└── templates/
    ├── index.html        # Витрина
    ├── login.html        # Страница входа для витрины
    └── admin/
        ├── admin.html    # Панель администратора
        └── login.html    # Страница входа для админки

### Безопасность

- Пароли хэшируются с помощью `generate_password_hash` из Werkzeug и хранятся отдельно в `passwords.json`.
    
- Маршруты с правами администратора защищены декораторами.
    
- AJAX-запросы из админки содержат заголовок `X-Requested-With` для корректной обработки истечения сессии.
    

### Настройка

- Все визуальные параметры (фон, цвета, шрифт, масштаб кнопок и т.п.) сохраняются для каждого пользователя и изменяются через интерфейс администратора.
    
- Язык можно переключить на странице входа или в админке; выбор сохраняется.
    

### Решение проблем

- Если при входе возникает ошибка `KeyError: 'users'`, удалите старый файл `links.json` (если он есть) и перезапустите сервер для создания новых файлов данных.
    
- Убедитесь, что порты 5000 и 5001 не заняты другими программами.
    

---

## License / Лицензия

MIT License

Copyright (c) 2025 Company_web_links

Permission is hereby granted, free of charge, to any person obtaining a copy  
of this software and associated documentation files (the "Software"), to deal  
in the Software without restriction, including without limitation the rights  
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell  
copies of the Software, and to permit persons to whom the Software is  
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all  
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR  
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,  
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE  
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER  
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,  
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE  
SOFTWARE.