from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium_stealth import stealth
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from simhash import Simhash
import hashlib, time, requests, re, io, base64
from PIL import Image
import numpy as np
from urllib.parse import urljoin
import cv2
import imagehash
from io import BytesIO
import pytesseract
import easyocr
import cairosvg
import re
from detector.logo_com import extract_logo_candidates, load_logo_image

def get_html(domain):
    def prepare_url(base, with_www=True):
        if not base.startswith("http"):
            if with_www and not base.startswith("www."):
                base = "www." + base
            base = "https://" + base
        return base

    attempts = [True, False]
    html, final_url = None, None
    screenshot_array = None
    logo_hashes = []

    for attempt in attempts:
        url = prepare_url(domain, with_www=attempt)
        print(f"\n[INFO] 🌐 Trying: {url}")

        options = Options()
        options.add_argument('--ignore-certificate-errors')
        options.add_argument("--headless=new")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--ignore-ssl-errors")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

        stealth(driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
        )

        try:
            driver.set_page_load_timeout(30)
            driver.get(url)
            time.sleep(10)
            html = driver.page_source
            final_url = driver.current_url

            # Screenshot (PIL image array)
            png = driver.get_screenshot_as_png()
            screenshot = Image.open(io.BytesIO(png)).convert("RGB")
            screenshot_array = np.array(screenshot)

            driver.quit()
            break
        except Exception as e:
            print(f"[ERROR] ❌ Failed to load {url}: {e}")
            driver.quit()
            continue

    if not html:
        return {}, [], "0" * 16, None, [], "", ""

    soup = BeautifulSoup(html, 'html.parser')

    # Tag count (original logic)
    tag_counts = {tag: len(soup.find_all(tag)) for tag in ['div', 'nav', 'footer', 'section', 'form', 'input', 'header', 'a']}

    # CSS hashes (original logic)
    css_hashes = []
    for link in soup.find_all('link', rel='stylesheet'):
        href = link.get('href')
        if href:
            css_url = urljoin(final_url, href)
            try:
                res = requests.get(css_url, timeout=25)
                if res.status_code == 200:
                    h = hashlib.sha256(res.text.encode()).hexdigest()
                    css_hashes.append(h)
            except Exception:
                pass
    css_hashes.sort()

    # Visible text
    visible_text = soup.get_text(separator=' ', strip=True)
    visible_text_clean = re.sub(r'\s+', ' ', visible_text)

    # Simhash
    if visible_text_clean:
        simhash_int = Simhash(visible_text_clean).value
        simhash_hex = hex(simhash_int).replace("0x", "").zfill(16)
    else:
        simhash_hex = "0" * 16

    # -------------------------
    # Brand Name Extraction
    # -------------------------
    brand_candidates = []

    if soup.title and soup.title.string:
        brand_candidates.append(soup.title.string.strip())

    for meta in soup.find_all('meta'):
        if meta.get('name') in ['og:site_name', 'application-name', 'twitter:title']:
            brand_candidates.append(meta.get('content', '').strip())

    h1 = soup.find('h1')
    if h1:
        brand_candidates.append(h1.text.strip())

    # Choose the most frequent / shortest name as brand
    brand_candidates = list(filter(lambda x: 3 <= len(x) <= 40, brand_candidates))
    brand_candidates = list(set(brand_candidates))
    brand_candidates.sort(key=lambda x: len(x))
    extracted_brand_name = brand_candidates[0] if brand_candidates else ""

    # -------------------------
    # Logo Extraction (refactored)
    # -------------------------
    logo_candidates = extract_logo_candidates(soup, final_url)
    # You can now process logo_candidates as needed (e.g., download, hash, compare)

    # -------------------------
    # OCR Fallback for Brand Name
    # -------------------------
    def ocr_extract_brand(img_array):
        try:
            text = pytesseract.image_to_string(Image.fromarray(img_array))
            return text.strip()
        except Exception:
            try:
                reader = easyocr.Reader(['en'])
                result = reader.readtext(img_array)
                return " ".join([r[1] for r in result])
            except Exception:
                return ""

    if not extracted_brand_name:
        ocr_text = ocr_extract_brand(screenshot_array)
        if ocr_text:
            extracted_brand_name = ocr_text.split("\n")[0]

    return tag_counts, css_hashes, simhash_hex, screenshot_array, logo_candidates, visible_text_clean, extracted_brand_name
