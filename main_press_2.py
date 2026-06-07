import os
import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# -----------------------------
# LINE通知
# -----------------------------
LINE_TOKEN = os.getenv("LINE_TOKEN")  # Render の環境変数から取得

def send_line(message):
    if not LINE_TOKEN:
        print("LINE_TOKEN が設定されていません")
        return
    url = "https://notify-api.line.me/api/notify"
    headers = {"Authorization": f"Bearer {LINE_TOKEN}"}
    data = {"message": message}
    requests.post(url, headers=headers, data=data)


# -----------------------------
# 最新プレスリリース取得（Selenium）
# -----------------------------
def get_latest_press():
    url = "https://www.westjr.co.jp/press/?area=0&year=2026&month=0#search_result"

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
    driver.get(url)
    time.sleep(3)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()

    first = soup.select_one(".list-press li a")
    if not first:
        return None, None

    title = first.select_one(".title").text.strip()
    link = "https://www.westjr.co.jp" + first.get("href")

    return title, link


# -----------------------------
# メイン処理
# -----------------------------
def main():
    print("JR西日本プレスリリース監視開始")

    # 最新情報取得
    title, link = get_latest_press