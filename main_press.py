import requests
from bs4 import BeautifulSoup
import json
import os
import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


# ★ LINE設定
CHANNEL_TOKEN = "p681SFaut4G4YWOlHczPnWStNBLUaxqceXWrGeWWA99jwkw3o2E1Zt5l0kLfePEZVx1Zmk4sgIWvVCVEtlg65btLMhvM+kfgxUW2GpRZ6mwMNmrppWDavOcUwZG2/PZM3Cqe1JUU0kVQQ+d30BmpTgdB04t89/1O/w1cDnyilFU="
USER_ID = "Udbe00bf485b6c49656ad8a32c538da30"

# ★ 保存ファイル
SAVE_FILE = "latest_press.json"


# ---------------------------------------------------------
# ① Seleniumドライバ作成
# ---------------------------------------------------------
def create_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    return driver


# ---------------------------------------------------------
# ② JR西日本の最新プレスリリースを取得（Selenium）
# ---------------------------------------------------------
def get_latest_press():
    url = "https://www.westjr.co.jp/press/?area=0&year=2026&month=0#search_result"

    driver = create_driver()
    driver.get(url)
    time.sleep(3)  # JS描画待ち

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()

    first = soup.select_one(".list-press li a")
    if first is None:
        raise Exception("プレスリリースが取得できませんでした")

    title = first.select_one(".title").text.strip()
    link = "https://www.westjr.co.jp" + first.get("href")

    return {"title": title, "link": link}


# ---------------------------------------------------------
# ③ LINE通知
# ---------------------------------------------------------
def send_line(message):
    url = "https://api.line.me/v2/bot/message/push"
    headers = {
        "Content-Type": "application/json; charset=UTF-8",
        "Authorization": f"Bearer {CHANNEL_TOKEN}"
    }
    data = {
        "to": USER_ID,
        "messages": [{"type": "text", "text": message}]
    }
    requests.post(url, headers=headers, json=data)


# ---------------------------------------------------------
# ④ 前回データ読み込み・保存
# ---------------------------------------------------------
def load_last_press():
    if not os.path.exists(SAVE_FILE):
        return None
    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_latest_press(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------
# ⑤ 更新チェック
# ---------------------------------------------------------
def check_update():
    latest = get_latest_press()
    last = load_last_press()

    # 初回は保存だけ
    if last is None:
        save_latest_press(latest)
        return

    # タイトルが変わっていたら更新通知
    if latest["title"] != last["title"]:
        message = f"【JR西日本プレスリリース更新】\n{latest['title']}\n{latest['link']}"
        send_line(message)
        save_latest_press(latest)