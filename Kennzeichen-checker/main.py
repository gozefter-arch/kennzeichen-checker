import os
import time
import schedule
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import telegram

# Telegram Config aus Railway ENV Variablen
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
KENNZEICHEN = os.getenv("KENNZEICHEN", "GM-K-61")

bot = telegram.Bot(token=BOT_TOKEN)

def check_kennzeichen():
    print(f"Prüfe {KENNZEICHEN}...")

    # Teile das Kennzeichen auf
    try:
        prefix, letters, numbers = KENNZEICHEN.split("-")
    except ValueError:
        bot.send_message(chat_id=CHAT_ID, text=f"❌ Ungültiges Kennzeichen-Format: {KENNZEICHEN}")
        return

    # Selenium Chrome Options
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)
    driver.get("https://wunschkennzeichen.adac-shop.de/")

    time.sleep(2)

    # Felder befüllen – IDs ggf. anpassen nach Seitenprüfung!
    driver.find_element(By.NAME, "platePrefix").send_keys(prefix)
    driver.find_element(By.NAME, "plateChars").send_keys(letters)
    driver.find_element(By.NAME, "plateDigits").send_keys(numbers)

    driver.find_element(By.ID, "plateCheckSubmit").click()
    time.sleep(3)

    try:
        result = driver.find_element(By.CLASS_NAME, "result-text").text
    except:
        result = "⚠️ Ergebnis nicht gefunden"

    print("Ergebnis:", result)
    bot.send_message(chat_id=CHAT_ID, text=f"🔎 {KENNZEICHEN}: {result}")

    driver.quit()

# Alle Stunde prüfen
schedule.every().hour.do(check_kennzeichen)

print("Bot gestartet – läuft stündlich auf Railway.")
while True:
    schedule.run_pending()
    time.sleep(1)
