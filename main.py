import os
import time
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

def get_latest_downloaded_file(download_dir):
    files = [os.path.join(download_dir, f) for f in os.listdir(download_dir)]
    files = [f for f in files if f.lower().endswith(".pdf")]
    if not files:
        return None
    return max(files, key=os.path.getctime)

def generate_scvmbirther_pdfs(num, language, inkludera_mbc, driver_path):
    output_dir = r"D:\Spel\Rollspel\MorkBorg\Karaktarer"
    temp_download_dir = os.path.join(os.getcwd(), "temp_downloads")
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(temp_download_dir, exist_ok=True)

    options = Options()
    options.add_experimental_option("prefs", {
        "download.default_directory": temp_download_dir,
        "savefile.default_directory": temp_download_dir,
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True,
        "printing.print_preview_sticky_settings.appState": '{"version":2,"selectedDestinationId":"Save as PDF","recentDestinations":[{"id":"Save as PDF","origin":"local"}],"selectedDestinationOrigin":"local","marginTop":0,"marginLeft":0,"marginBottom":0,"marginRight":0,"mediaSize":{"height_microns":210000,"width_microns":297000,"name":"ISO_A4"},"scalingType":3,"scaling":100,"isHeaderFooterEnabled":false,"isLandscapeEnabled":true}'
    })
    options.add_argument('--kiosk-printing')

    service = Service(executable_path=driver_path)
    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get("https://scvmbirther.makedatanotlore.dev/")
        time.sleep(2)

        # 🌍 Byt språk
        if language.lower().startswith("s"):
            try:
                lang_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Byt till svenska')]")
                lang_button.click()
                print("🌍 Bytte till svenska.")
                time.sleep(1)
            except:
                print("⚠️ Språkknappen hittades inte – kanske redan på svenska?")

        # 📦 Aktivera MBC om valt
        if inkludera_mbc:
            try:
                mbc_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Inkludera material från MBC')]")
                mbc_button.click()
                print("📦 Inkluderade material från MBC.")
                time.sleep(1)
            except:
                print("⚠️ Kunde inte hitta MBC-knappen.")

        for i in range(1, num + 1):
            print(f"🖨️ Skapar karaktär {i}...")

            # 🖨️ Klicka på "Skriv ut den här"
            print_button = driver.find_element(By.XPATH,
                "//button[contains(text(), 'Skriv ut den här') or contains(text(), 'Print this one')]"
            )
            print_button.click()
            time.sleep(2)

            # 💾 Hämta PDF
            downloaded_pdf = None
            retries = 0
            while not downloaded_pdf and retries < 10:
                time.sleep(0.5)
                downloaded_pdf = get_latest_downloaded_file(temp_download_dir)
                retries += 1

            if downloaded_pdf:
                basename = os.path.basename(downloaded_pdf)
                if inkludera_mbc:
                    name, ext = os.path.splitext(basename)
                    basename = f"{name}_MBC{ext}"
                dest_path = os.path.join(output_dir, basename)
                shutil.move(downloaded_pdf, dest_path)
                print(f"✔ Sparade: {dest_path}")
            else:
                print("❌ Kunde inte spara PDF.")

            # 💀 Klicka på "döda/skapa ny"
            buttons = driver.find_elements(By.TAG_NAME, "button")
            kill_button = None
            for button in buttons:
                text = button.text.lower()
                if any(phrase in text for phrase in ["döda", "skapa", "kill", "make a new"]):
                    kill_button = button
                    break

            if kill_button:
                kill_button.click()
                time.sleep(1)
            else:
                print("❌ Kunde inte hitta knappen för att döda/skapa ny karaktär.")
                break

    except Exception as e:
        print(f"❌ Ett fel uppstod: {e}")
    finally:
        driver.quit()
        try:
            os.rmdir(temp_download_dir)
        except:
            pass

if __name__ == "__main__":
    antal = int(input("Hur många karaktärer vill du skapa? "))
    språk = input("Vill du ha karaktärerna på svenska eller engelska? (sv/en): ").strip().lower()
    inkludera_mbc = input("Vill du inkludera material från MBC? (ja/nej): ").strip().lower().startswith("j")
    chromedriver_path = r"C:\Tools\chromedriver\chromedriver.exe"
    generate_scvmbirther_pdfs(antal, språk, inkludera_mbc, chromedriver_path)
