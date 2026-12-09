import requests
import time
import os
import sys
import json
from datetime import datetime, timezone

LICHESS_TOKEN = os.environ.get("LICHESS_TOKEN")
CLUB_ID = "zipfile_chess_bot"

if not LICHESS_TOKEN:
    print("❌ КРИТИЧЕСКАЯ ОШИБКА: Переменная LICHESS_TOKEN не найдена!")
    sys.exit(1)

HEADERS = {"Authorization": f"Bearer {LICHESS_TOKEN}"}

def check_and_join():
    url = f"https://lichess.org/api/team/{CLUB_ID}/arena"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        
        tournaments = []
        for line in response.text.splitlines():
            if line.strip():
                tournaments.append(json.loads(line))
                
    except Exception as e:
        print(f"[Разведчик] Ошибка получения турниров: {e}")
        return

    print(f"[Разведчик] Найдено турниров в API: {len(tournaments)}")
    now = datetime.now(timezone.utc)
    joined_count = 0

    for tour in tournaments:
        tour_name = tour.get("fullName", "Без названия")
        
        starts_at = tour.get("startsAt")
        if starts_at:
            if isinstance(starts_at, int):
                start_time = datetime.fromtimestamp(starts_at / 1000, tz=timezone.utc)
            else:
                start_time = datetime.fromisoformat(starts_at.replace("Z", "+00:00"))
                
            if start_time < now: 
                continue

        tour_id = tour["id"]
        join_url = f"https://lichess.org/api/tournament/{tour_id}/join"
        try:
            join_resp = requests.post(join_url, headers=HEADERS, timeout=10)
            
            if join_resp.status_code == 200:
                print(f"[Разведчик] ✅ Успешно записались в: {tour_name}")
                joined_count += 1
            elif join_resp.status_code == 403:
                print(f"[Разведчик] ⛔ Отказ: боты запрещены в '{tour_name}' (403)")
            elif join_resp.status_code == 400:
                print(f"[Разведчик] ⏭️ Уже участвуем или нельзя войти: {tour_name} (400)")
            else:
                print(f"[Разведчик] ❌ Ошибка входа в {tour_name}: {join_resp.status_code} {join_resp.text}")
        except Exception as e:
            print(f"[Разведчик] Ошибка запроса: {e}")
            
        time.sleep(2)

    print(f"\n[Разведчик] Работа окончена. Записались в турниров: {joined_count}")

if __name__ == "__main__":
    print("[Разведчик] Запущен. Проверяю турниры...")
    check_and_join()
    print("[Разведчик] Завершил работу и ушел спать.")
