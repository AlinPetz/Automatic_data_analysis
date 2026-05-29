import time
import unicodedata
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from webdriver_manager.chrome import ChromeDriverManager


BASE_URL = "https://dgpci.mai.gov.ro"
STATS_URL = "https://dgpci.mai.gov.ro/news-and-media/statistica"


def normalize(text):
    return (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("utf-8")
        .lower()
        .strip()
    )


def start_driver(download_path):
    options = Options()

    prefs = {
        "download.default_directory": str(download_path.resolve()),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
    }

    options.add_experimental_option("prefs", prefs)
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    return driver


def accept_cookies(driver):
    try:
        button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'DE ACORD')]")
            )
        )
        button.click()
        time.sleep(1)
    except:
        pass


def wait_for_download(folder, timeout=60):
    start = time.time()

    while time.time() - start < timeout:
        files = list(folder.glob("*"))

        if files and not any(f.suffix == ".crdownload" for f in files):
            return files

        time.sleep(1)

    return []


def download_latest_statistics(download_dir):
    download_dir = Path(download_dir)
    download_dir.mkdir(parents=True, exist_ok=True)

    print("Download folder:", download_dir)

    driver = start_driver(download_dir)

    try:
        driver.get(STATS_URL)
        time.sleep(5)

        accept_cookies(driver)

        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight * 0.35);"
        )
        time.sleep(2)

        titles = driver.find_elements(By.CSS_SELECTOR, "h4.news-title")

        registration_items = []

        for title in titles:
            raw_text = title.text.strip()
            text = normalize(raw_text)

            if "inmatriculari" in text:
                registration_items.append(title)
                print(raw_text)

        print("Found registration items:", len(registration_items))

        if not registration_items:
            raise Exception("No registration items found.")

        latest_item = registration_items[0]
        latest_title = latest_item.text.strip()

        print("Clicking:", latest_title)

        link_el = latest_item.find_element(By.TAG_NAME, "a")

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            link_el
        )
        time.sleep(1)

        ActionChains(driver).move_to_element(link_el).pause(0.5).click(link_el).perform()

        time.sleep(4)

        print("Current page:", driver.current_url)

        download_btn = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//a[contains(., 'Descarcă')]")
            )
        )

        print("Clicking download button...")

        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            download_btn
        )
        time.sleep(1)

        ActionChains(driver).move_to_element(download_btn).pause(0.5).click(download_btn).perform()

        downloaded_files = wait_for_download(download_dir, timeout=60)

        print("Downloaded files:")
        for file in downloaded_files:
            print(file)

        if not downloaded_files:
            raise TimeoutError("Download did not complete.")

        return downloaded_files

    finally:
        driver.quit()