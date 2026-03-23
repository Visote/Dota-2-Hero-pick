import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def get_counters_selenium(hero_name):
    chrome_options = Options()
    # Твой путь к Brave
    chrome_options.binary_location = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    
    # Настройки для стабильности
    chrome_options.add_argument("--remote-allow-origins=*")
    # chrome_options.add_argument("--headless") # Раскомментируй, чтобы скрыть окно браузера

    # Запускаем драйвер
    driver = webdriver.Chrome(options=chrome_options)

    # Формируем URL для DotaBuff
    url_name = hero_name.lower().replace(" ", "-").replace("'", "")
    url = f"https://www.dotabuff.com/heroes/{url_name}/counters"
    
    try:
        print(f"📡 Открываю страницу для: {hero_name}...")
        driver.get(url)
        
        # Ждем 10 секунд (важно для прогрузки таблиц и обхода защиты)
        time.sleep(10) 
        
        # УТОЧНЕННЫЙ ПОИСК: Ищем ссылки только внутри таблицы контрпиков
        # Селектор ищет ссылки на героев внутри строк (tr) таблицы
        hero_links = driver.find_elements(By.CSS_SELECTOR, "section article table tbody tr a[href*='/heroes/']")
        
        counters = []
        for link in hero_links:
            name_found = link.text.strip()
            
            # Фильтруем мусор: 
            # 1. Имя не пустое
            # 2. Это не сам наш герой
            # 3. Это не технические надписи типа "View All" или "Lanes"
            if name_found and name_found.lower() != hero_name.lower():
                forbidden_words = ["view all", "meta", "trends", "lanes", "most played", "win rate"]
                if name_found.lower() not in forbidden_words:
                    if name_found not in counters:
                        counters.append(name_found)
            
            # Нам нужно только топ-5 самых жестких контрпиков
            if len(counters) >= 5:
                break
        
        if counters:
            print(f"✅ Успех для {hero_name}: {counters}")
        else:
            print(f"⚠️ Не нашел контрпиков для {hero_name}. Возможно, селектор изменился.")
            
        return counters
        
    except Exception as e:
        print(f"❌ Критическая ошибка на {hero_name}: {e}")
        return []
    finally:
        # Всегда закрываем браузер, чтобы не забивать оперативную память
        driver.quit()

if __name__ == "__main__":
    # 1. АВТОМАТИЧЕСКИ ПОЛУЧАЕМ СПИСОК ВСЕХ ГЕРОЕВ ИЗ ТВОЕЙ БАЗЫ
    try:
        with open("clean_heroes.json", "r", encoding="utf-8") as f:
            all_heroes_data = json.load(f)
            # Извлекаем только имена
            heroes_to_parse = [h['name'] for h in all_heroes_data]
        print(f"📦 Загружено {len(heroes_to_parse)} героев из файла clean_heroes.json")
    except FileNotFoundError:
        print("❌ Файл clean_heroes.json не найден! Сначала запусти pro_parser.py")
        heroes_to_parse = []

    # 2. ЗАГРУЖАЕМ ТЕКУЩУЮ БАЗУ КОНТРПИКОВ (чтобы не парсить по второму кругу тех, кто уже есть)
    try:
        with open("manual_counters.json", "r", encoding="utf-8") as f:
            full_data = json.load(f)
    except:
        full_data = {}

    # 3. ЗАПУСКАЕМ ЦИКЛ ПО ВСЕМ ГЕРОЯМ
    for hero in heroes_to_parse:
        # ПРОПУСКАЕМ ГЕРОЯ, ЕСЛИ ОН УЖЕ ЕСТЬ В БАЗЕ (экономим время)
        if hero in full_data and len(full_data[hero]) >= 5:
            print(f"⏩ {hero} уже есть в базе, пропускаю...")
            continue

        result = get_counters_selenium(hero)
        if result:
            full_data[hero] = result
            # Сразу сохраняем
            with open("manual_counters.json", "w", encoding="utf-8") as f:
                json.dump(full_data, f, indent=4, ensure_ascii=False)
        
        time.sleep(2) # Пауза для стабильности

    print("\n🏁 БАЗА ПОЛНОСТЬЮ ОБНОВЛЕНА!")