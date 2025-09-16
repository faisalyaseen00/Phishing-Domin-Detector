import cv2
import numpy as np
import requests
import re
import base64
from PIL import Image
from io import BytesIO
from bs4 import BeautifulSoup
import cairosvg
from urllib.parse import urljoin

def load_logo_image(candidate):
    """Enhanced logo loading with validation"""
    try:
        img = None
        
        if isinstance(candidate, str) and candidate.strip().startswith("<svg"):
            png_data = cairosvg.svg2png(bytestring=candidate.encode())
            img = Image.open(BytesIO(png_data)).convert("RGB")
        elif isinstance(candidate, str) and candidate.lower().endswith(".svg"):
            res = requests.get(candidate, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            if res.status_code == 200:
                png_data = cairosvg.svg2png(bytestring=res.content)
                img = Image.open(BytesIO(png_data)).convert("RGB")
        elif isinstance(candidate, str):
            if candidate.startswith("data:image/"):
                header, encoded = candidate.split(",", 1)
                img_data = base64.b64decode(encoded)
                img = Image.open(BytesIO(img_data)).convert("RGB")
            else:
                res = requests.get(candidate, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                if res.status_code == 200:
                    img = Image.open(BytesIO(res.content)).convert("RGB")
        
        if img is None:
            return None
        
        # Validate image
        if img.size[0] < 16 or img.size[1] < 16:  # Too small
            return None
        
        if img.size[0] > 2000 or img.size[1] > 2000:  # Too large, resize
            img.thumbnail((800, 800), Image.Resampling.LANCZOS)
        
        img_array = np.array(img)
        
        # Check if image has meaningful content
        if len(np.unique(img_array)) < 10:
            return None
        
        return img_array
        
    except Exception as e:
        print(f"[Logo Load Error] {str(candidate)[:100]}: {e}")
        return None

def extract_logo_candidates(soup, final_url):
    """Enhanced logo extraction with better filtering"""
    logo_candidates = set()
    
    # High priority selectors with specific logo indicators
    high_priority_selectors = [
        'img[alt*="logo" i]',
        'img[src*="logo" i]',
        'img[class*="logo" i]',
        'img[id*="logo" i]',
        '.logo img',
        '#logo img',
        'header img',
        '.header img',
        '.brand img',
        '.navbar-brand img'
    ]
    
    for selector in high_priority_selectors:
        try:
            elements = soup.select(selector)
            for elem in elements:
                src = elem.get('src') or elem.get('data-src')
                if src:
                    logo_candidates.add(urljoin(final_url, src))
        except:
            continue
    
    # <link rel="icon"> and variants
    for link in soup.find_all("link"):
        rel = link.get("rel", [])
        if isinstance(rel, str):
            rel = [rel]
        
        if any(r in ["icon", "shortcut icon", "apple-touch-icon"] for r in rel):
            href = link.get("href")
            if href:
                logo_candidates.add(urljoin(final_url, href))
    
    # Meta tags (with logo filtering)
    for meta in soup.find_all("meta"):
        property_val = meta.get("property", "").lower()
        name_val = meta.get("name", "").lower()
        
        if "og:image" in property_val or "twitter:image" in name_val:
            content = meta.get("content")
            if content and ("logo" in content.lower() or "brand" in content.lower()):
                logo_candidates.add(urljoin(final_url, content))
    
    # Inline style background-image
    for tag in soup.find_all(style=True):
        style = tag["style"]
        for match in re.findall(r"background-image:\s*url\(['\"]?(.*?)['\"]?\)", style):
            if "logo" in match.lower():
                logo_candidates.add(urljoin(final_url, match))
    
    # SVG logos (with context checking)
    for svg in soup.find_all("svg"):
        parent = svg.parent
        if parent:
            parent_attrs = str(parent.get('class', [])) + str(parent.get('id', ''))
            if any(keyword in parent_attrs.lower() for keyword in ['logo', 'brand', 'header']):
                logo_candidates.add(str(svg))
    
    # Filter out obvious non-logos
    filtered_candidates = []
    exclude_patterns = [
        r'social', r'share', r'icon-\d+x\d+', r'avatar', r'profile',
        r'ad[s]?', r'banner', r'promo', r'thumb', r'placeholder'
    ]
    
    for candidate in logo_candidates:
        if not any(re.search(pattern, candidate.lower()) for pattern in exclude_patterns):
            filtered_candidates.append(candidate)
    
    # Add fallback favicon
    filtered_candidates.append(urljoin(final_url, "/favicon.ico"))
    
    return filtered_candidates

def extract_and_load_logos(soup, final_url, max_logos=5):
    """
    Extract logo candidates and load them as numpy arrays
    Args:
        soup: BeautifulSoup object of the webpage
        final_url: Base URL for resolving relative paths
        max_logos: Maximum number of logos to load (for performance)
    Returns:
        list: List of loaded logo images as numpy arrays
    """
    candidates = extract_logo_candidates(soup, final_url)
    loaded_logos = []
    
    for i, candidate in enumerate(candidates[:max_logos]):
        logo_img = load_logo_image(candidate)
        if logo_img is not None:
            loaded_logos.append({
                'image': logo_img,
                'source': candidate,
                'index': i
            })
    
    print(f"[Logo Extraction] Found {len(candidates)} candidates, loaded {len(loaded_logos)} valid logos")
    return loaded_logos

