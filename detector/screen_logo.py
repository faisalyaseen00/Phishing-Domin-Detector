import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim

class SimpleVisualLogoComparison:
    """
    Simplified but effective visual logo comparison
    focusing on screenshot regions where logos typically appear
    """
    
    def extract_logo_regions(self, screenshot):
        """
        Extract potential logo regions from screenshot
        """
        if screenshot is None:
            return []

        h, w = screenshot.shape[:2]
        
        # Define logo zones (where logos typically appear)
        regions = [
            {'name': 'header_left', 'bbox': (0, 0, w//3, h//6), 'weight': 1.0},
            {'name': 'header_center', 'bbox': (w//3, 0, w//3, h//6), 'weight': 0.8},
            {'name': 'nav_area', 'bbox': (0, h//6, w, h//8), 'weight': 0.6},
            {'name': 'sidebar_top', 'bbox': (0, 0, w//4, h//3), 'weight': 0.4}
        ]
        
        extracted_regions = []
        for region in regions:
            x, y, rw, rh = region['bbox']
            x, y = max(0, x), max(0, y)
            rw, rh = min(rw, w-x), min(rh, h-y)
            if rw > 0 and rh > 0:
                region_img = screenshot[y:y+rh, x:x+rw]
                extracted_regions.append({
                    'image': region_img,
                    'weight': region['weight'],
                    'name': region['name']
                })
        return extracted_regions
    
    def preprocess_region(self, region_img):
        if len(region_img.shape) == 3:
            gray = cv2.cvtColor(region_img, cv2.COLOR_RGB2GRAY)
        else:
            gray = region_img

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)

        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(enhanced, -1, kernel)
        return sharpened
    
    def compute_simple_lbp(self, gray_img):
        h, w = gray_img.shape
        lbp = np.zeros((h-2, w-2), dtype=np.uint8)

        for i in range(1, h-1):
            for j in range(1, w-1):
                center = gray_img[i, j]
                code = 0
                neighbors = [
                    gray_img[i-1, j-1], gray_img[i-1, j], gray_img[i-1, j+1],
                    gray_img[i, j+1], gray_img[i+1, j+1], gray_img[i+1, j],
                    gray_img[i+1, j-1], gray_img[i, j-1]
                ]
                for k, neighbor in enumerate(neighbors):
                    if neighbor >= center:
                        code |= (1 << k)
                lbp[i-1, j-1] = code
        return lbp
    
    def compute_region_features(self, region_img):
        preprocessed = self.preprocess_region(region_img)
        features = {}
        hist = cv2.calcHist([preprocessed], [0], None, [256], [0, 256])
        features['histogram'] = hist.flatten() / hist.sum()
        edges = cv2.Canny(preprocessed, 50, 150)
        features['edge_density'] = np.sum(edges > 0) / edges.size
        lbp = self.compute_simple_lbp(preprocessed)
        features['lbp_hist'] = np.histogram(lbp, bins=256, range=(0, 256))[0]
        if len(region_img.shape) == 3:
            features['color_variance'] = np.var(region_img, axis=(0,1))
        return features
    
    def compare_regions(self, region1, region2):
        target_size = (200, 150)
        r1_resized = cv2.resize(region1, target_size)
        r2_resized = cv2.resize(region2, target_size)
        scores = {}

        try:
            ssim_score, _ = ssim(r1_resized, r2_resized, full=True)
            scores['ssim'] = max(0, ssim_score)
        except:
            scores['ssim'] = 0

        try:
            result = cv2.matchTemplate(r2_resized, r1_resized, cv2.TM_CCOEFF_NORMED)
            scores['template'] = max(0, np.max(result))
        except:
            scores['template'] = 0

        try:
            features1 = self.compute_region_features(r1_resized)
            features2 = self.compute_region_features(r2_resized)

            hist_corr = cv2.compareHist(
                features1['histogram'].astype(np.float32),
                features2['histogram'].astype(np.float32),
                cv2.HISTCMP_CORREL
            )
            scores['histogram'] = max(0, hist_corr)
            edge_sim = 1 - abs(features1['edge_density'] - features2['edge_density'])
            scores['edges'] = max(0, edge_sim)
        except:
            scores['histogram'] = 0
            scores['edges'] = 0

        weights = {'ssim': 0.4, 'template': 0.3, 'histogram': 0.2, 'edges': 0.1}
        final_score = sum(scores[k] * weights[k] for k in weights)
        return final_score, scores
    
    def compare_screenshots(self, screenshot1, screenshot2):
        """
        Main comparison function with fail-safe for NoneType inputs
        """
        if screenshot1 is None or screenshot2 is None:
            print("[WARNING] One or both screenshots are None. Skipping logo comparison.")
            return 0.0, {"error": "Screenshot(s) missing or failed to load."}

        regions1 = self.extract_logo_regions(screenshot1)
        regions2 = self.extract_logo_regions(screenshot2)

        best_score = 0.0
        best_match = None

        for r1 in regions1:
            for r2 in regions2:
                score, details = self.compare_regions(r1['image'], r2['image'])
                weighted_score = score * r1['weight'] * r2['weight']

                if weighted_score > best_score:
                    best_score = weighted_score
                    best_match = {
                        'score': weighted_score,
                        'region1': r1['name'],
                        'region2': r2['name'],
                        'details': details
                    }

        return best_score, best_match if best_match else {"note": "No matching regions"}

# ⬇️ Drop-in utility function
def compare_screenshot_logos(screenshot1, screenshot2):
    """
    Drop-in replacement for your current logo comparison
    with built-in error handling
    """
    if screenshot1 is None or screenshot2 is None:
        print("[LOGO DETECTION] Skipping logo comparison — screenshot is missing.")
        return 0.0, {"error": "One or both screenshots missing"}

    comparator = SimpleVisualLogoComparison()
    score, details = comparator.compare_screenshots(screenshot1, screenshot2)
    return score, details
