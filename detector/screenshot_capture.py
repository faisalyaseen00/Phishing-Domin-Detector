import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from PIL import Image
import numpy as np
import io
import time

def stealth_screenshot_capture(url, wait_time=15):
    """
    Opens the URL in a stealth undetected Chrome, captures page_source and screenshot.

    Args:
        url (str): Target website URL.
        wait_time (int): Seconds to wait for page load.

    Returns:
        html (str): The page source HTML.
        screenshot_array (np.array): Screenshot as RGB numpy array.
        final_url (str): The final URL after redirects.
    """
    options = Options()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--ignore-ssl-errors")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-infobars")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    driver = uc.Chrome(options=options)

    try:
        driver.set_page_load_timeout(30)
        driver.get(url)
        time.sleep(wait_time)

        html = driver.page_source
        final_url = driver.current_url

        png = driver.get_screenshot_as_png()
        screenshot = Image.open(io.BytesIO(png)).convert("RGB")
        screenshot_array = np.array(screenshot)

        driver.quit()
        return html, screenshot_array, final_url

    except Exception as e:
        driver.quit()
        raise e
