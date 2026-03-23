import streamlit as st
import json

# 1. Загрузка данных
@st.cache_data # Добавили кэширование для мгновенной работы
def load_data():
    try:
        with open("clean_heroes.json", "r", encoding="utf-8") as f:
            heroes = json.load(f)
        with open("manual_counters.json", "r", encoding="utf-8") as f:
            counters = json.load(f)
        return heroes, counters
    except Exception as e:
        st.error(f"❌ Ошибка: Убедитесь, что файлы .json в папке с проектом. ({e})")
        return [], {}

heroes_db, manual_counters = load_data()

# Настройка страницы
st.set_page_config(page_title="Dota 2 Logic Picker", page_icon="🎯", layout="wide")
st.title("🎯 Dota 2 Logic Picker v3.5")
st.markdown("---")

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def get_hero_icon(hero_name):
    """Ссылка на иконку героя из Steam"""
    clean = hero_name.lower().replace(" ", "_").replace("-", "").replace("'", "")
    return f"https://cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/heroes/{clean}.png"

def get_enemy_priority(enemy_name, heroes_list):
    """Приоритет: Коры важнее саппортов"""
    for h in heroes_list:
        if h['name'] == enemy_name:
            pos = [str(p) for p in h.get('positions', [])]
            if "1" in pos or "2" in pos: return 2.5
            if "3" in pos: return 1.5
    return 1.0

# --- ИНТЕРФЕЙС (БОКОВАЯ ПАНЕЛЬ) ---
with st.sidebar:
    st.header("Настройки Драфта")
    my_role = st.selectbox("Твоя позиция:", ["1", "2", "3", "4", "5"])
    
    all_names = sorted([h['name'] for h in heroes_db])
    enemy_names = st.multiselect("Враги (Pick Order):", all_names)
    
    st.divider()
    st.info(f"База данных: {len(heroes_db)} героев")
    if "Ursa" in [h['name'] for h in heroes_db]:
        st.caption("✅ Ursa активна")

# --- ЛОГИКА РАСЧЕТА ---
if enemy_names:
    recommendations = []
    
    for hero in heroes_db:
        # Фильтр по твоим ручным ролям
        hero_positions = [str(p).strip() for p in hero.get('positions', [])]
        
        if str(my_role).strip() in hero_positions:
            final_score = 0
            i_counter_them = []
            they_counter_me = []
            h_name = hero['name']

            for enemy in enemy_names:
                # 1. ПЛЮС: Если наш герой в списке контрпиков врага
                if enemy in manual_counters and h_name in manual_counters[enemy]:
                    prio = get_enemy_priority(enemy, heroes_db)
                    final_score += 100 * prio
                    i_counter_them.append(enemy)
                
                # 2. МИНУС: Если враг в списке контрпиков нашего героя
                if h_name in manual_counters and enemy in manual_counters[h_name]:
                    final_score -= 150 # Штраф за контрпик
                    they_counter_me.append(enemy)

            recommendations.append({
                "name": h_name,
                "score": round(final_score),
                "plus": i_counter_them,
                "minus": they_counter_me,
                "icon": get_hero_icon(h_name)
            })

    # Сортировка: Сначала лучшие баллы
    results = sorted(recommendations, key=lambda x: x['score'], reverse=True)

    # ВЫВОД РЕЗУЛЬТАТОВ
    st.subheader(f"Топ рекомендаций для Позиции {my_role}")
    
    # Создаем сетку для вывода (по 2 героя в ряд для компактности)
    cols = st.columns(2)
    
    for idx, r in enumerate(results[:12]): # Показываем топ-12
        with cols[idx % 2]:
            with st.container(border=True):
                c1, c2 = st.columns([1, 3])
                with c1:
                    st.image(r['icon'])
                with c2:
                    if r['score'] > 0:
                        st.success(f"**{r['name']}** (+{r['score']})")
                        st.caption(f"✅ Хорош против: {', '.join(r['plus'])}")
                    elif r['score'] == 0:
                        st.info(f"**{r['name']}** (Нейтрально)")
                        st.caption("⚖️ Нет прямых угроз или преимуществ")
                    else:
                        st.error(f"**{r['name']}** ({r['score']})")
                        st.caption(f"❌ Уязвим к: {', '.join(r['minus'])}")

else:
    st.info("👈 Выберите вражеских героев в боковой панели, чтобы начать анализ матча.")