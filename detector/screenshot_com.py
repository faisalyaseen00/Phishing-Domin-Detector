import cv2
from skimage.metrics import structural_similarity as ssim
import numpy as np

def compare_screenshot_ssim(main_img, phish_img):
    try:
        # Resize images to standard size for fair comparison (CTM360 does similar)
        standard_size = (500, 500)
        main_resized = cv2.resize(main_img, standard_size)
        phish_resized = cv2.resize(phish_img, standard_size)

        # Convert to grayscale
        gray_main = cv2.cvtColor(main_resized, cv2.COLOR_RGB2GRAY)
        gray_phish = cv2.cvtColor(phish_resized, cv2.COLOR_RGB2GRAY)

        # Apply SSIM
        score, _ = ssim(gray_main, gray_phish, full=True)
        return score

    except Exception:
        return 0.0
