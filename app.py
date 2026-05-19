import os
import json
import threading
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, make_response
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, 'users.json')
PASSWORDS_FILE = os.path.join(BASE_DIR, 'passwords.json')
TRANSLATIONS_FILE = os.path.join(BASE_DIR, 'translations.json')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'svg', 'webp'}

ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
data_lock = threading.Lock()

# ---------- Пользователи ----------
def load_users():
    if not os.path.exists(USERS_FILE):
        default = [{"id": 1, "username": ADMIN_USERNAME, "role": "admin", "language": "ru"}]
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=2)
        return default
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def load_passwords():
    if not os.path.exists(PASSWORDS_FILE):
        default = {"1": generate_password_hash(ADMIN_PASSWORD)}
        with open(PASSWORDS_FILE, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=2)
        return default
    with open(PASSWORDS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_passwords(passwords):
    with open(PASSWORDS_FILE, 'w', encoding='utf-8') as f:
        json.dump(passwords, f, indent=2, ensure_ascii=False)

def get_password_hash(user_id):
    passwords = load_passwords()
    return passwords.get(str(user_id))

def set_password(user_id, password):
    passwords = load_passwords()
    passwords[str(user_id)] = generate_password_hash(password)
    save_passwords(passwords)

def check_user_password(user_id, password):
    pwd_hash = get_password_hash(user_id)
    return pwd_hash and check_password_hash(pwd_hash, password)

# ---------- Данные пользователя ----------
def get_user_data_file(user_id):
    return os.path.join(BASE_DIR, f'user_{user_id}.json')

def load_user_data(user_id):
    filepath = get_user_data_file(user_id)
    if not os.path.exists(filepath):
        default = {
            "tabs": [{"id": 1, "name": "Главная страница", "image": "", "position": 0, "buttons": []}],
            "global_scale": 140,
            "appearance": {
                "columns": 4, "gap": 20, "borderRadius": 24, "dragEnabled": True,
                "fontFamily": "system-ui", "buttonLogoScale": 50,
                "brandLogoScale": 60, "brandLogoPosition": "bottom", "gapAuto": False
            },
            "branding": {
                "logo": "",
                "title": "Ресурсы компании",
                "theme": "dark",
                "background": {
                    "type": "gradient",
                    "value": "radial-gradient(circle at top, #2d2d2d, #1a1a1a)",
                    "opacity": 1
                },
                "colors": {
                    "bg": "#2d2d2d", "text": "#e0e0e0",
                    "glassBg": "rgba(255,255,255,0.06)", "glassBorder": "rgba(255,255,255,0.1)",
                    "cardBg": "rgba(255,255,255,0.08)", "cardBorder": "rgba(255,255,255,0.15)",
                    "accent": "#818cf8"
                }
            }
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=2)
        return default
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_user_data(user_id, data):
    with data_lock:
        with open(get_user_data_file(user_id), 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------- Переводы ----------
def load_translations():
    if not os.path.exists(TRANSLATIONS_FILE):
        default_trans = {
            "ru": {
                "login": "Вход", "username": "Логин", "password": "Пароль",
                "login_button": "Войти", "error_invalid": "Неверные данные",
                "admin_panel": "Панель управления", "content": "Контент",
                "design": "Оформление", "users": "Пользователи",
                "add_button": "Добавить кнопку", "button_name": "Название",
                "button_url": "URL", "logo": "Логотип", "tab": "Вкладка",
                "add_tab": "+ Новая вкладка", "edit": "✎", "delete": "✕",
                "save": "Сохранить", "cancel": "Отмена", "move_to": "Переместить в...",
                "branding": "Брендирование и тема", "company_logo": "Логотип компании",
                "title": "Заголовок", "theme": "Тема", "dark": "Тёмная", "light": "Светлая",
                "background": "Фон", "bg_type": "Тип фона", "gradient": "Градиент",
                "pattern": "Паттерн", "image": "Изображение", "opacity": "Прозрачность (0-1)",
                "colors": "Цвета темы", "bg_color": "Фон страницы", "text_color": "Цвет текста",
                "glass_bg": "Стекло (фон панелей)", "glass_border": "Рамка стекла",
                "card_bg": "Фон карточек", "card_border": "Рамка карточек", "accent": "Акцент",
                "appearance": "Внешний вид", "font": "Шрифт", "columns": "Колонок",
                "gap": "Отступ (px)", "auto_gap": "Авто-отступ", "border_radius": "Радиус скругления (px)",
                "button_logo_scale": "Масштаб логотипов кнопок (%)",
                "brand_logo_scale": "Размер логотипа компании (px)",
                "brand_logo_position": "Положение заголовка", "drag": "Перетаскивание",
                "scale": "Масштаб кнопок", "logout": "Выйти",
                "user_management": "Управление пользователями", "add_user": "Добавить пользователя",
                "role": "Роль", "admin_role": "Администратор", "user_role": "Пользователь",
                "language": "Язык", "change_password": "Сменить пароль",
                "new_password": "Новый пароль", "confirm_delete": "Вы уверены?",
                "left": "Слева", "right": "Справа", "top": "Над логотипом", "bottom": "Под логотипом",
                "create_user_title": "Новый пользователь", "edit_user_title": "Редактирование пользователя",
                "create_tab_title": "Новая вкладка", "tab_name": "Название вкладки", "tab_image": "Изображение (необязательно)"
            }
        }
        with open(TRANSLATIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_trans, f, indent=2, ensure_ascii=False)
        return default_trans
    with open(TRANSLATIONS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

translations = load_translations()

def get_translations(lang):
    return translations.get(lang, translations.get('ru', {}))

# ---------- Приложения ----------
front_app = Flask(__name__, template_folder='templates')
front_app.secret_key = secrets.token_hex(16)

admin_app = Flask(__name__,
                  template_folder=os.path.join(BASE_DIR, 'templates', 'admin'),
                  static_folder=os.path.join(BASE_DIR, 'static'))
admin_app.secret_key = secrets.token_hex(16)

# ---------- Декораторы ----------
def front_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'error': 'Authentication required', 'redirect': '/login'}), 401
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'error': 'Authentication required', 'redirect': '/login'}), 401
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'error': 'Authentication required', 'redirect': '/login'}), 401
            return redirect(url_for('admin_login'))
        users = load_users()
        user = next((u for u in users if u['id'] == session['user_id']), None)
        if not user or user.get('role') != 'admin':
            return "Доступ запрещён", 403
        return f(*args, **kwargs)
    return decorated

# ---------- Главная витрина (5000) ----------
@front_app.route('/')
@front_login_required
def index():
    users = load_users()
    user = next((u for u in users if u['id'] == session['user_id']), None)
    if not user:
        session.clear()
        return redirect(url_for('login'))
    data = load_user_data(user['id'])
    tabs = data.get('tabs', [])
    tabs = sorted(tabs, key=lambda t: t.get('position', 0))
    for tab in tabs:
        tab['buttons'] = sorted(tab.get('buttons', []), key=lambda b: b.get('position', 0))
    return render_template('index.html',
                           tabs=tabs,
                           global_scale=data.get('global_scale', 140),
                           appearance=data.get('appearance', {}),
                           branding=data.get('branding', {}),
                           current_username=user['username'])

@front_app.route('/login', methods=['GET', 'POST'])
def login():
    lang = request.cookies.get('lang', 'ru')
    t = get_translations(lang)
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        user = next((u for u in users if u['username'] == username), None)
        if user and check_user_password(user['id'], password):
            session['user_id'] = user['id']
            return redirect(url_for('index'))
        return render_template('login.html', t=t, error=t.get('error_invalid', 'Неверные данные'), lang=lang)
    return render_template('login.html', t=t, lang=lang)

@front_app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ---------- API экспорта/импорта ----------
@front_app.route('/api/export')
@front_login_required
def export_data():
    user_id = session['user_id']
    data = load_user_data(user_id)
    tab_ids = request.args.get('tabs', '')
    selected_ids = set()
    if tab_ids:
        try:
            selected_ids = set(int(x.strip()) for x in tab_ids.split(',') if x.strip().isdigit())
        except:
            pass
    export_tabs = []
    for tab in data.get('tabs', []):
        if not selected_ids or tab['id'] in selected_ids:
            export_tabs.append({
                "id": tab['id'],
                "name": tab['name'],
                "image": tab.get('image', ''),
                "buttons": [{"name": b['name'], "url": b['url'], "logo": b['logo']} for b in tab.get('buttons', [])]
            })
    return jsonify({"tabs": export_tabs})

@front_app.route('/api/import', methods=['POST'])
@front_login_required
def import_data():
    user_id = session['user_id']
    data = load_user_data(user_id)
    file = request.files.get('file')
    if not file:
        return jsonify({'error': 'Файл не предоставлен'}), 400
    try:
        imported = json.load(file)
    except:
        return jsonify({'error': 'Неверный формат JSON'}), 400
    imported_tabs = imported.get('tabs', [])
    existing_tabs = data.get('tabs', [])
    max_tab_id = max([t['id'] for t in existing_tabs], default=0)
    max_btn_id = max([b['id'] for t in existing_tabs for b in t.get('buttons', [])], default=0)

    for imp_tab in imported_tabs:
        existing_tab = next((t for t in existing_tabs if t['name'] == imp_tab['name']), None)
        if existing_tab:
            existing_buttons = existing_tab.get('buttons', [])
            for imp_btn in imp_tab.get('buttons', []):
                if not any(b['name'] == imp_btn['name'] and b['url'] == imp_btn['url'] for b in existing_buttons):
                    max_btn_id += 1
                    new_btn = {
                        "id": max_btn_id,
                        "name": imp_btn['name'],
                        "url": imp_btn['url'],
                        "logo": imp_btn.get('logo', ''),
                        "position": max([b.get('position', 0) for b in existing_buttons], default=-1) + 1
                    }
                    existing_buttons.append(new_btn)
            existing_tab['buttons'] = existing_buttons
        else:
            max_tab_id += 1
            new_tab = {
                "id": max_tab_id,
                "name": imp_tab['name'],
                "image": imp_tab.get('image', ''),
                "position": max([t.get('position', 0) for t in existing_tabs], default=-1) + 1,
                "buttons": []
            }
            for imp_btn in imp_tab.get('buttons', []):
                max_btn_id += 1
                new_tab['buttons'].append({
                    "id": max_btn_id,
                    "name": imp_btn['name'],
                    "url": imp_btn['url'],
                    "logo": imp_btn.get('logo', ''),
                    "position": len(new_tab['buttons'])
                })
            existing_tabs.append(new_tab)
    data['tabs'] = existing_tabs
    save_user_data(user_id, data)
    return jsonify({'success': True})

# ---------- Админка (5001) ----------
@admin_app.route('/')
@admin_login_required
def admin_root():
    return redirect(url_for('admin_panel'))

@admin_app.route('/admin')
@admin_login_required
def admin_panel():
    users = load_users()
    user = next((u for u in users if u['id'] == session['user_id']), None)
    if not user:
        return redirect(url_for('admin_login'))
    lang = session.get('lang', user.get('language', 'ru'))
    t = get_translations(lang)
    data = load_user_data(user['id'])
    tabs = data.get('tabs', [])
    tabs = sorted(tabs, key=lambda t: t.get('position', 0))
    for tab in tabs:
        tab['buttons'] = sorted(tab.get('buttons', []), key=lambda b: b.get('position', 0))
    all_users = users if user['role'] == 'admin' else []
    return render_template('admin.html',
                           tabs=tabs,
                           global_scale=data.get('global_scale', 140),
                           appearance=data.get('appearance', {}),
                           branding=data.get('branding', {}),
                           users=all_users,
                           current_user=user,
                           t=t,
                           lang=lang)

@admin_app.route('/login', methods=['GET', 'POST'])
def admin_login():
    lang = request.cookies.get('lang', 'ru')
    t = get_translations(lang)
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        user = next((u for u in users if u['username'] == username), None)
        if user and check_user_password(user['id'], password):
            session['user_id'] = user['id']
            session['lang'] = user.get('language', 'ru')
            return redirect(url_for('admin_panel'))
        return render_template('login.html', t=t, error=t.get('error_invalid', 'Неверные данные'), lang=lang)
    return render_template('login.html', t=t, lang=lang)

@admin_app.route('/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@admin_app.route('/set_language', methods=['POST'])
@admin_login_required
def set_language():
    lang = request.json.get('lang', 'ru')
    session['lang'] = lang
    users = load_users()
    user = next((u for u in users if u['id'] == session['user_id']), None)
    if user:
        user['language'] = lang
        save_users(users)
    resp = make_response(jsonify({'success': True}))
    resp.set_cookie('lang', lang, max_age=60*60*24*365)
    return resp

# ---------- API контента ----------
@admin_app.route('/admin/tabs', methods=['POST'])
@admin_login_required
def add_tab():
    user_id = session['user_id']
    data = load_user_data(user_id)
    name = request.form.get('name', 'Новая вкладка').strip()
    file = request.files.get('image')
    image_filename = ''
    if file and file.filename != '' and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        image_filename = f"tab_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(file.filename)}"
        file.save(os.path.join(UPLOAD_FOLDER, image_filename))
    tabs = data.get('tabs', [])
    new_id = max([t['id'] for t in tabs], default=0) + 1
    max_pos = max([t.get('position', 0) for t in tabs], default=-1)
    new_pos = max_pos + 1
    tab = {
        'id': new_id,
        'name': name,
        'image': image_filename,
        'position': new_pos,
        'buttons': []
    }
    tabs.append(tab)
    data['tabs'] = tabs
    save_user_data(user_id, data)
    return jsonify(tab), 201

@admin_app.route('/admin/tabs/<int:tab_id>', methods=['PUT'])
@admin_login_required
def update_tab(tab_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    tab = next((t for t in data.get('tabs', []) if t['id'] == tab_id), None)
    if not tab:
        return jsonify({'error': 'Вкладка не найдена'}), 404
    if 'name' in request.form:
        tab['name'] = request.form.get('name', '').strip()
    file = request.files.get('image')
    if file and file.filename != '' and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        image_filename = f"tab_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(file.filename)}"
        file.save(os.path.join(UPLOAD_FOLDER, image_filename))
        if tab.get('image'):
            old_path = os.path.join(UPLOAD_FOLDER, tab['image'])
            if os.path.exists(old_path):
                os.remove(old_path)
        tab['image'] = image_filename
    save_user_data(user_id, data)
    return jsonify(tab)

@admin_app.route('/admin/tabs/<int:tab_id>', methods=['DELETE'])
@admin_login_required
def delete_tab(tab_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    tab = next((t for t in data.get('tabs', []) if t['id'] == tab_id), None)
    if not tab:
        return jsonify({'error': 'Вкладка не найдена'}), 404
    if tab.get('image'):
        img_path = os.path.join(UPLOAD_FOLDER, tab['image'])
        if os.path.exists(img_path):
            os.remove(img_path)
    for btn in tab.get('buttons', []):
        logo_path = os.path.join(UPLOAD_FOLDER, btn.get('logo', ''))
        if os.path.exists(logo_path):
            os.remove(logo_path)
    data['tabs'] = [t for t in data['tabs'] if t['id'] != tab_id]
    save_user_data(user_id, data)
    return jsonify({'success': True})

# ---------- Кнопки ----------
@admin_app.route('/admin/buttons', methods=['POST'])
@admin_login_required
def add_button():
    user_id = session['user_id']
    data = load_user_data(user_id)
    tab_id = request.form.get('tab_id', 1, type=int)
    tab = next((t for t in data.get('tabs', []) if t['id'] == tab_id), None)
    if not tab:
        return jsonify({'error': 'Вкладка не найдена'}), 404
    name = request.form.get('name', '').strip()
    url = request.form.get('url', '').strip()
    if not name or not url:
        return jsonify({'error': 'Имя и URL обязательны'}), 400
    file = request.files.get('logo')
    if not file or file.filename == '':
        return jsonify({'error': 'Файл логотипа обязателен'}), 400
    if not allowed_file(file.filename):
        return jsonify({'error': 'Недопустимый формат'}), 400
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(file.filename)}"
    file.save(os.path.join(UPLOAD_FOLDER, filename))
    buttons = tab.get('buttons', [])
    new_id = max([b['id'] for b in buttons], default=0) + 1
    max_pos = max([b.get('position', 0) for b in buttons], default=-1)
    new_pos = max_pos + 1
    new_btn = {
        'id': new_id,
        'name': name,
        'url': url,
        'logo': filename,
        'position': new_pos
    }
    buttons.append(new_btn)
    tab['buttons'] = buttons
    save_user_data(user_id, data)
    return jsonify({'success': True, 'button': new_btn}), 201

@admin_app.route('/admin/buttons/<int:button_id>', methods=['PUT'])
@admin_login_required
def update_button(button_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    found_btn = None
    found_tab = None
    for tab in data.get('tabs', []):
        for btn in tab.get('buttons', []):
            if btn['id'] == button_id:
                found_btn = btn
                found_tab = tab
                break
        if found_btn:
            break
    if not found_btn:
        return jsonify({'error': 'Кнопка не найдена'}), 404
    if 'name' in request.form:
        found_btn['name'] = request.form['name'].strip()
    if 'url' in request.form:
        found_btn['url'] = request.form['url'].strip()
    file = request.files.get('logo')
    if file and file.filename != '' and allowed_file(file.filename):
        if found_btn.get('logo'):
            old_path = os.path.join(UPLOAD_FOLDER, found_btn['logo'])
            if os.path.exists(old_path):
                os.remove(old_path)
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(file.filename)}"
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        found_btn['logo'] = filename
    save_user_data(user_id, data)
    return jsonify({'success': True, 'button': found_btn})

@admin_app.route('/admin/buttons/<int:button_id>', methods=['DELETE'])
@admin_login_required
def delete_button(button_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    for tab in data.get('tabs', []):
        for btn in tab.get('buttons', []):
            if btn['id'] == button_id:
                logo_path = os.path.join(UPLOAD_FOLDER, btn['logo'])
                if os.path.exists(logo_path):
                    os.remove(logo_path)
                tab['buttons'] = [b for b in tab['buttons'] if b['id'] != button_id]
                save_user_data(user_id, data)
                return jsonify({'success': True})
    return jsonify({'error': 'Кнопка не найдена'}), 404

@admin_app.route('/admin/buttons/<int:button_id>/move', methods=['POST'])
@admin_login_required
def move_button(button_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    req = request.get_json(silent=True)
    if not req or 'tab_id' not in req:
        return jsonify({'error': 'Не указан tab_id'}), 400
    target_tab_id = req['tab_id']
    found_btn = None
    source_tab = None
    for tab in data.get('tabs', []):
        for btn in tab.get('buttons', []):
            if btn['id'] == button_id:
                found_btn = btn
                source_tab = tab
                break
        if found_btn:
            break
    if not found_btn:
        return jsonify({'error': 'Кнопка не найдена'}), 404
    target_tab = next((t for t in data.get('tabs', []) if t['id'] == target_tab_id), None)
    if not target_tab:
        return jsonify({'error': 'Вкладка не найдена'}), 404
    if source_tab == target_tab:
        return jsonify({'message': 'Уже в этой вкладке'}), 200
    source_tab['buttons'] = [b for b in source_tab['buttons'] if b['id'] != button_id]
    target_buttons = target_tab.get('buttons', [])
    max_pos = max([b.get('position', 0) for b in target_buttons], default=-1)
    found_btn['position'] = max_pos + 1
    target_buttons.append(found_btn)
    target_tab['buttons'] = target_buttons
    save_user_data(user_id, data)
    return jsonify({'success': True})

@admin_app.route('/admin/buttons/reorder/<int:tab_id>', methods=['POST'])
@admin_login_required
def reorder_buttons(tab_id):
    user_id = session['user_id']
    data = load_user_data(user_id)
    tab = next((t for t in data.get('tabs', []) if t['id'] == tab_id), None)
    if not tab:
        return jsonify({'error': 'Вкладка не найдена'}), 404
    req = request.get_json(silent=True)
    if not req or 'order' not in req:
        return jsonify({'error': 'Нет данных'}), 400
    buttons = tab.get('buttons', [])
    for idx, bid in enumerate(req['order']):
        for btn in buttons:
            if btn['id'] == bid:
                btn['position'] = idx
                break
    save_user_data(user_id, data)
    return jsonify({'success': True})

# ---------- Оформление ----------
@admin_app.route('/admin/scale', methods=['POST'])
@admin_login_required
def save_scale():
    user_id = session['user_id']
    data = load_user_data(user_id)
    req = request.get_json(silent=True)
    if not req or 'scale' not in req:
        return jsonify({'error': 'Нет данных'}), 400
    scale = int(req['scale'])
    data['global_scale'] = scale
    save_user_data(user_id, data)
    return jsonify({'success': True})

@admin_app.route('/admin/appearance', methods=['POST'])
@admin_login_required
def save_appearance():
    user_id = session['user_id']
    data = load_user_data(user_id)
    req = request.get_json(silent=True)
    if not req:
        return jsonify({'error': 'Нет данных'}), 400
    allowed_keys = {'columns', 'gap', 'borderRadius', 'dragEnabled',
                    'fontFamily', 'buttonLogoScale', 'brandLogoScale',
                    'brandLogoPosition', 'gapAuto'}
    update = {k: req[k] for k in allowed_keys if k in req}
    appearance = data.get('appearance', {})
    appearance.update(update)
    data['appearance'] = appearance
    save_user_data(user_id, data)
    return jsonify({'success': True})

@admin_app.route('/admin/branding', methods=['POST'])
@admin_login_required
def save_branding():
    user_id = session['user_id']
    data = load_user_data(user_id)
    branding = data.get('branding', {})
    appearance = data.get('appearance', {})
    title = request.form.get('title', '').strip()
    theme = request.form.get('theme', 'dark')
    bg_type = request.form.get('bg_type', 'gradient')
    bg_value = request.form.get('bg_value', '')
    bg_opacity = request.form.get('bg_opacity', 1, type=float)
    color_bg = request.form.get('color_bg', '#2d2d2d')
    color_text = request.form.get('color_text', '#e0e0e0')
    color_glassBg = request.form.get('color_glassBg', 'rgba(255,255,255,0.06)')
    color_glassBorder = request.form.get('color_glassBorder', 'rgba(255,255,255,0.1)')
    color_cardBg = request.form.get('color_cardBg', 'rgba(255,255,255,0.08)')
    color_cardBorder = request.form.get('color_cardBorder', 'rgba(255,255,255,0.15)')
    color_accent = request.form.get('color_accent', '#818cf8')
    logo_file = request.files.get('logo')
    bg_image_file = request.files.get('bg_image')
    # Новое поле позиции заголовка
    brand_logo_position = request.form.get('brand_logo_position', 'bottom')

    if title:
        branding['title'] = title
    if theme in ('dark', 'light'):
        branding['theme'] = theme

    if brand_logo_position in ('left', 'right', 'top', 'bottom'):
        appearance['brandLogoPosition'] = brand_logo_position

    if logo_file and logo_file.filename != '' and allowed_file(logo_file.filename):
        ext = logo_file.filename.rsplit('.', 1)[1].lower()
        filename = f"brand_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(logo_file.filename)}"
        logo_file.save(os.path.join(UPLOAD_FOLDER, filename))
        if branding.get('logo'):
            old_path = os.path.join(UPLOAD_FOLDER, branding['logo'])
            if os.path.exists(old_path):
                os.remove(old_path)
        branding['logo'] = filename

    if bg_image_file and bg_image_file.filename != '' and allowed_file(bg_image_file.filename):
        ext = bg_image_file.filename.rsplit('.', 1)[1].lower()
        bg_filename = f"bg_{datetime.now().strftime('%Y%m%d%H%M%S')}_{secure_filename(bg_image_file.filename)}"
        bg_image_file.save(os.path.join(UPLOAD_FOLDER, bg_filename))
        if branding.get('background', {}).get('type') == 'image' and branding['background'].get('value'):
            old_path = os.path.join(UPLOAD_FOLDER, branding['background']['value'])
            if os.path.exists(old_path):
                os.remove(old_path)
        bg_value = bg_filename

    branding['background'] = {
        'type': bg_type,
        'value': bg_value if bg_value else branding.get('background', {}).get('value', ''),
        'opacity': bg_opacity
    }
    branding['colors'] = {
        'bg': color_bg,
        'text': color_text,
        'glassBg': color_glassBg,
        'glassBorder': color_glassBorder,
        'cardBg': color_cardBg,
        'cardBorder': color_cardBorder,
        'accent': color_accent
    }
    data['branding'] = branding
    data['appearance'] = appearance
    save_user_data(user_id, data)
    return jsonify({'success': True})

# ---------- Управление пользователями ----------
@admin_app.route('/admin/users', methods=['POST'])
@admin_required
def create_user():
    users = load_users()
    username = request.json.get('username', '').strip()
    password = request.json.get('password', '')
    language = request.json.get('language', 'ru')
    if not username or not password:
        return jsonify({'error': 'Имя и пароль обязательны'}), 400
    if any(u['username'] == username for u in users):
        return jsonify({'error': 'Пользователь уже существует'}), 400
    new_id = max([u['id'] for u in users], default=0) + 1
    user = {
        'id': new_id,
        'username': username,
        'role': 'user',
        'language': language
    }
    users.append(user)
    save_users(users)
    set_password(new_id, password)
    load_user_data(new_id)
    return jsonify({'success': True, 'user': user}), 201

@admin_app.route('/admin/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    users = load_users()
    user = next((u for u in users if u['id'] == user_id), None)
    if not user:
        return jsonify({'error': 'Пользователь не найден'}), 404
    if 'password' in request.json and request.json['password']:
        set_password(user_id, request.json['password'])
    if 'language' in request.json:
        user['language'] = request.json['language']
    save_users(users)
    return jsonify({'success': True})

@admin_app.route('/admin/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    users = load_users()
    user = next((u for u in users if u['id'] == user_id), None)
    if not user:
        return jsonify({'error': 'Пользователь не найден'}), 404
    if user['id'] == 1:
        return jsonify({'error': 'Нельзя удалить главного администратора'}), 400
    users = [u for u in users if u['id'] != user_id]
    save_users(users)
    filepath = get_user_data_file(user_id)
    if os.path.exists(filepath):
        os.remove(filepath)
    passwords = load_passwords()
    if str(user_id) in passwords:
        del passwords[str(user_id)]
        save_passwords(passwords)
    return jsonify({'success': True})

if __name__ == '__main__':
    import threading
    def run_front():
        front_app.run(host='0.0.0.0', port=5000, debug=False)
    def run_admin():
        admin_app.run(host='0.0.0.0', port=5001, debug=False)
    threading.Thread(target=run_front, daemon=True).start()
    run_admin()