import streamlit as st
import json
import os
import hashlib
import time
from datetime import datetime

# --- Конфигурация страницы ---
st.set_page_config(page_title="Конструктор чек-листов", page_icon="✅", layout="centered")

# --- Константы и настройки ---
DB_FILE = 'checklists.json'

THEMES = {
    "Светлая": "repeating-linear-gradient(45deg, #f0f0f0 0px, #f0f0f0 2px, #ffffff 2px, #ffffff 8px)",
    "Тёмная": "repeating-linear-gradient(45deg, #2a2a2a 0px, #2a2a2a 2px, #1a1a1a 2px, #1a1a1a 8px)",
    "Синяя": "repeating-linear-gradient(45deg, #0e2954 0px, #0e2954 2px, #19376d 2px, #19376d 8px)",
    "Зелёная": "repeating-linear-gradient(45deg, #134e5e 0px, #134e5e 2px, #1b6070 2px, #1b6070 8px)"
}

# --- Функции работы с данными ---
def load_data():
    if not os.path.exists(DB_FILE):
        return {}
    try:
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}

def save_data(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

db = load_data()

# --- CSS и Дизайн ---
def inject_css(theme_name="Светлая"):
    bg_gradient = THEMES.get(theme_name, THEMES["Светлая"])
    
    css = f"""
    <style>
    /* Полосатый фон в зависимости от темы */
    [data-testid="stAppViewContainer"] {{
        background: {bg_gradient} !important;
        background-attachment: fixed !important;
    }}

    /* Круглая аватарка */
    .avatar-wrapper {{
        display: flex;
        justify-content: center;
        margin-bottom: 20px;
    }}
    .round-avatar {{
        width: 80px; 
        height: 80px;
        background-color: white;
        border-radius: 50%;
        display: flex; 
        align-items: center; 
        justify-content: center;
        font-size: 40px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.15);
    }}

    /* Круглые чекбоксы */
    .stCheckbox div[role="checkbox"] {{
        border-radius: 50% !important;
    }}

    /* Скруглённые кнопки и кастомные цвета */
    div[data-testid="stButton"] button {{
        border-radius: 30px !important;
        border: none !important;
        transition: all 0.3s ease;
    }}
    
    /* Стандартные (secondary) кнопки — Фиолетовый градиент */
    div[data-testid="stButton"] button[kind="secondary"] {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
    }}

    /* Primary кнопки (Удалить) — Красные */
    div[data-testid="stButton"] button[kind="primary"] {{
        background: #dc3545 !important;
        color: white !important;
    }}

    /* Скруглённые текстовые поля (карточки-подобные) */
    .stTextInput input, .stSelectbox div[data-baseweb="select"] {{
        border-radius: 24px !important;
    }}
    
    /* Карточки-контейнеры (st.container с border=True) */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        border-radius: 24px !important;
        background-color: rgba(255, 255, 255, 0.05) !important;
    }}

    /* Скруглённый прогресс-бар бирюзового цвета */
    .stProgress > div > div > div > div {{
        background-color: #4facfe !important;
        border-radius: 20px !important;
    }}
    .stProgress > div > div {{
        border-radius: 20px !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# Отрисовка аватарки
st.markdown("<div class='avatar-wrapper'><div class='round-avatar'>📝</div></div>", unsafe_allow_html=True)

# --- Боковая панель ---
st.sidebar.title("Меню управления")
mode = st.sidebar.radio("Выберите режим:", ["Создать новый чек-лист", "Открыть существующий"])

st.sidebar.markdown("---")
if st.sidebar.button("🗑 Удалить все чек-листы", type="primary"):
    st.session_state.confirm_delete = True

if st.session_state.get("confirm_delete", False):
    st.sidebar.warning("Удалить ВСЕ данные?")
    col_y, col_n = st.sidebar.columns(2)
    if col_y.button("Да"):
        save_data({})
        st.session_state.confirm_delete = False
        st.sidebar.success("Очищено!")
        time.sleep(1)
        st.rerun()
    if col_n.button("Нет"):
        st.session_state.confirm_delete = False
        st.rerun()

# --- Логика режимов ---
if mode == "Создать новый чек-лист":
    inject_css("Светлая") # Дефолтная тема для меню создания
    st.header("✨ Создать новый чек-лист")
    
    with st.container(border=True):
        title = st.text_input("Название чек-листа", placeholder="Мои планы на выходные...")
        
        if 'create_items_count' not in st.session_state:
            st.session_state.create_items_count = 1
            
        items = []
        for i in range(st.session_state.create_items_count):
            item_text = st.text_input(f"Пункт {i+1}", key=f"new_item_{i}")
            if item_text.strip():
                items.append(item_text.strip())
                
        if st.button("➕ Добавить пункт"):
            st.session_state.create_items_count += 1
            st.rerun()
            
        theme = st.selectbox("Тема оформления", list(THEMES.keys()))
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Создать чек-лист"):
            if not title:
                st.warning("Укажите название чек-листа!")
            elif not items:
                st.warning("Добавьте хотя бы один заполненный пункт!")
            else:
                # Генерация 8-символьного ID
                raw_str = f"{title}_{time.time()}".encode()
                new_id = hashlib.md5(raw_str).hexdigest()[:8]
                
                db[new_id] = {
                    "title": title,
                    "items": items,
                    "theme": theme,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                save_data(db)
                
                st.success(f"Чек-лист успешно создан!")
                # Используем HTML для зеленого "копировать"-подобного текста
                st.markdown(f"Ваш ID: <b style='color: #28a745; font-size: 20px;'>{new_id}</b> (сохраните его)", unsafe_allow_html=True)
                st.balloons()
                
                # Сброс полей
                st.session_state.create_items_count = 1
                for key in list(st.session_state.keys()):
                    if key.startswith("new_item_"):
                        del st.session_state[key]


elif mode == "Открыть существующий":
    st.header("📂 Открыть чек-лист")
    
    # Ввод ID должен быть со стилизацией дефолтной темы, пока не найдем чек-лист
    checklist_id = st.text_input("Введите ID чек-листа (8 символов):", max_chars=8)
    
    if checklist_id:
        if checklist_id in db:
            cl_data = db[checklist_id]
            
            # Применяем тему загруженного чек-листа
            inject_css(cl_data["theme"])
            
            with st.container(border=True):
                st.markdown(f"### {cl_data['title']}")
                st.caption(f"Создан: {cl_data['created_at']}")
                
                items = cl_data["items"]
                total_items = len(items)
                completed_count = 0
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Отрисовка чекбоксов и подсчет выполненных
                for i, item_name in enumerate(items):
                    state_key = f"chk_{checklist_id}_{i}"
                    
                    # Инициализируем состояние в session_state, если его там нет
                    if state_key not in st.session_state:
                        st.session_state[state_key] = False
                        
                    is_checked = st.checkbox(item_name, key=state_key)
                    if is_checked:
                        completed_count += 1
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Прогресс бар
                progress_ratio = completed_count / total_items if total_items > 0 else 0
                progress_percent = int(progress_ratio * 100)
                
                st.progress(progress_ratio)
                st.write(f"**{completed_count} из {total_items} выполнено** ({progress_percent}%)")
                
                # Поздравление при 100%
                if progress_percent == 100:
                    st.success("🎉 Поздравляем! Все задачи выполнены!")
                    # Запускаем шарики один раз, чтобы не спамить при каждом перерендере
                    if not st.session_state.get(f"baloons_shown_{checklist_id}", False):
                        st.balloons()
                        st.session_state[f"baloons_shown_{checklist_id}"] = True
                else:
                    st.session_state[f"baloons_shown_{checklist_id}"] = False

                st.markdown("---")
                
                # Кнопки управления чек-листом
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Сбросить все"):
                        for i in range(total_items):
                            st.session_state[f"chk_{checklist_id}_{i}"] = False
                        st.rerun()
                        
                with col2:
                    if st.button("Удалить чек-лист", type="primary"):
                        del db[checklist_id]
                        save_data(db)
                        st.warning("Чек-лист удалён!")
                        time.sleep(1)
                        st.rerun()
        else:
            inject_css("Светлая")
            st.error("❌ Чек-лист с таким ID не найден. Проверьте правильность ввода.")
    else:
        inject_css("Светлая")