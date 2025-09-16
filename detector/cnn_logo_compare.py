from skimage.metrics import structural_similarity as ssim
import imagehash
import torch
import cv2
import numpy as np
from .logo_com import load_logo_image
from PIL import Image
import torchvision.transforms as transforms
from torchvision.models import efficientnet_b0
from torch.nn.functional import cosine_similarity

def preprocess_logo(img, target_size=200):
    """Enhanced logo preprocessing with better handling of transparency and cropping"""
    if img is None or img.size == 0:
        return None
    
    try:
        # Handle transparency better
        if img.shape[-1] == 4:  # RGBA
            alpha = img[..., 3]
            mask = alpha > 128
            
            rgb_img = img[..., :3].copy()
            if np.sum(mask) > 0:
                dominant_color = np.median(rgb_img[mask], axis=0)
            else:
                dominant_color = [255, 255, 255]
            
            rgb_img[~mask] = dominant_color
            img = rgb_img
        
        # Convert to grayscale
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        else:
            gray = img
        
        # Adaptive thresholding instead of fixed threshold
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Find contours and get meaningful content
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            min_area = gray.shape[0] * gray.shape[1] * 0.01
            valid_contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            if valid_contours:
                all_points = np.vstack(valid_contours)
                x, y, w, h = cv2.boundingRect(all_points)
                
                padding = min(w, h) // 10
                x = max(0, x - padding)
                y = max(0, y - padding)
                w = min(gray.shape[1] - x, w + 2 * padding)
                h = min(gray.shape[0] - y, h + 2 * padding)
                
                cropped = gray[y:y + h, x:x + w]
            else:
                cropped = gray
        else:
            cropped = gray
        
        # Maintain aspect ratio while resizing
        h, w = cropped.shape
        if h > w:
            new_h = target_size
            new_w = int(w * target_size / h)
        else:
            new_w = target_size
            new_h = int(h * target_size / w)
        
        resized = cv2.resize(cropped, (new_w, new_h))
        
        # Pad to square
        pad_h = (target_size - new_h) // 2
        pad_w = (target_size - new_w) // 2
        padded = np.pad(resized, 
                      ((pad_h, target_size - new_h - pad_h), 
                       (pad_w, target_size - new_w - pad_w)), 
                      mode='constant', constant_values=255)
        
        return padded
        
    except Exception as e:
        print(f'[Preprocess Logo Error] {e}')
        return None

def compare_logo_robust(main_logo, phish_logo):
    """Enhanced traditional computer vision comparison"""
    if main_logo is None or phish_logo is None:
        return 0.0
    
    try:
        main_prep = preprocess_logo(main_logo)
        phish_prep = preprocess_logo(phish_logo)
        
        if main_prep is None or phish_prep is None:
            return 0.0
        
        scores = {}
        
        # 1. SSIM Score
        try:
            ssim_score, _ = ssim(main_prep, phish_prep, full=True)
            scores['ssim'] = max(0, ssim_score)
        except:
            scores['ssim'] = 0.0
        
        # 2. Enhanced Perceptual Hash (higher resolution)
        try:
            main_pil = Image.fromarray(main_prep)
            phish_pil = Image.fromarray(phish_prep)
            hash1 = imagehash.phash(main_pil, hash_size=16)
            hash2 = imagehash.phash(phish_pil, hash_size=16)
            hash_diff = hash1 - hash2
            phash_score = 1 - (hash_diff / len(hash1.hash) ** 2)
            scores['phash'] = max(0, phash_score)
        except:
            scores['phash'] = 0.0
        
        # 3. Template Matching
        try:
            result = cv2.matchTemplate(phish_prep, main_prep, cv2.TM_CCOEFF_NORMED)
            template_score = np.max(result)
            scores['template'] = max(0, template_score)
        except:
            scores['template'] = 0.0
        
        # 4. Histogram Comparison
        try:
            hist1 = cv2.calcHist([main_prep], [0], None, [256], [0, 256])
            hist2 = cv2.calcHist([phish_prep], [0], None, [256], [0, 256])
            hist_score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            scores['histogram'] = max(0, hist_score)
        except:
            scores['histogram'] = 0.0
        
        # 5. Feature matching with SIFT (better than ORB for logos)
        try:
            sift = cv2.SIFT_create()
            kp1, des1 = sift.detectAndCompute(main_prep, None)
            kp2, des2 = sift.detectAndCompute(phish_prep, None)
            
            if des1 is not None and des2 is not None and len(des1) > 10 and len(des2) > 10:
                bf = cv2.BFMatcher()
                matches = bf.knnMatch(des1, des2, k=2)
                
                # Apply ratio test
                good_matches = []
                for match_pair in matches:
                    if len(match_pair) == 2:
                        m, n = match_pair
                        if m.distance < 0.7 * n.distance:
                            good_matches.append(m)
                
                sift_score = min(len(good_matches) / 20, 1.0)
                scores['sift'] = sift_score
            else:
                scores['sift'] = 0.0
        except:
            scores['sift'] = 0.0
        
        # Weighted combination
        weights = {
            'ssim': 0.3,
            'phash': 0.25,
            'template': 0.2,
            'sift': 0.15,
            'histogram': 0.1
        }
        
        final_score = sum(scores[method] * weight for method, weight in weights.items())
        
        # Consensus boost
        high_scores = sum(1 for score in scores.values() if score > 0.7)
        if high_scores >= 3:
            final_score = min(1.0, final_score * 1.1)
        
        return final_score
        
    except Exception as e:
        print(f'[Logo Robust Compare Error] {e}')
        return 0.0

# CNN-based Logo Embedder
class EfficientNetEmbedder:
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = efficientnet_b0(pretrained=True)
        self.model.classifier = torch.nn.Identity()
        self.model.eval()
        self.model.to(self.device)
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def get_embedding(self, img: np.ndarray) -> torch.Tensor:
        """Get embedding for logo image"""
        if isinstance(img, np.ndarray):
            if len(img.shape) == 2:  # grayscale
                img = Image.fromarray(img).convert('RGB')
            else:
                img = Image.fromarray(img)
        
        img = img.convert('RGB')
        tensor = self.transform(img).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            embedding = self.model(tensor)
        
        return embedding.squeeze(0)

# Global embedder instance
_embedder = None

def get_embedder():
    """Get global embedder instance"""
    global _embedder
    if _embedder is None:
        _embedder = EfficientNetEmbedder()
    return _embedder

def compare_logo_cnn(main_logo, phish_logo):
    """
    Compare two logo images using CNN (EfficientNet) embeddings and cosine similarity.
    Args:
        main_logo (np.ndarray): Main logo image
        phish_logo (np.ndarray): Phishing logo image
    Returns:
        float: Similarity score between 0 and 1
    """
    if main_logo is None or phish_logo is None:
        return 0.0
    
    try:
        embedder = get_embedder()
        
        # Preprocess images for better CNN performance
        main_prep = preprocess_logo(main_logo, target_size=224)
        phish_prep = preprocess_logo(phish_logo, target_size=224)
        
        if main_prep is None or phish_prep is None:
            return 0.0
        
        # Get embeddings
        emb1 = embedder.get_embedding(main_prep)
        emb2 = embedder.get_embedding(phish_prep)
        
        # Calculate cosine similarity
        sim = cosine_similarity(emb1.unsqueeze(0), emb2.unsqueeze(0)).item()
        
        # Normalize to [0, 1] with better scaling
        sim = max(0.0, min(1.0, (sim + 1) / 2))
        
        # Apply sigmoid-like transformation for better distribution
        sim = 1 / (1 + np.exp(-5 * (sim - 0.5)))
        
        return sim
        
    except Exception as e:
        print(f'[CNN Logo Compare Error] {e}')
        return 0.0

def compare_logo_hybrid(main_logo, phish_logo):
    """
    Hybrid comparison combining traditional CV and CNN methods
    Args:
        main_logo (np.ndarray): Main logo image
        phish_logo (np.ndarray): Phishing logo image
    Returns:
        float: Combined similarity score between 0 and 1
    """
    if main_logo is None or phish_logo is None:
        return 0.0
    
    try:
        # Get scores from both methods
        cv_score = compare_logo_robust(main_logo, phish_logo)
        cnn_score = compare_logo_cnn(main_logo, phish_logo)
        
        # Weighted combination (CNN gets higher weight)
        hybrid_score = 0.6 * cnn_score + 0.4 * cv_score
        
        # Boost if both methods agree
        if cv_score > 0.7 and cnn_score > 0.7:
            hybrid_score = min(1.0, hybrid_score * 1.15)
        
        return hybrid_score
        
    except Exception as e:
        print(f'[Hybrid Logo Compare Error] {e}')
        return 0.0

def best_logo_similarity(main_candidates, phish_candidates, compare_func=compare_logo_hybrid):
    """
    Find best logo similarity between candidate lists
    Args:
        main_candidates: List of main website logo candidates
        phish_candidates: List of phishing website logo candidates  
        compare_func: Comparison function to use (default: hybrid)
    Returns:
        float: Best similarity score found
    """
    best_score = 0.0
    comparison_count = 0
    
    # Limit comparisons to avoid excessive processing
    main_limit = min(len(main_candidates), 5)
    phish_limit = min(len(phish_candidates), 5)
    
    for i, main_logo in enumerate(main_candidates[:main_limit]):
        main_img = load_logo_image(main_logo)
        if main_img is None:
            continue
            
        for j, phish_logo in enumerate(phish_candidates[:phish_limit]):
            phish_img = load_logo_image(phish_logo)
            if phish_img is None:
                continue
                
            score = compare_func(main_img, phish_img)
            comparison_count += 1
            
            if score > best_score:
                best_score = score
                print(f"[Best Match] Score: {score:.3f} | Main: {str(main_logo)[:50]}... | Phish: {str(phish_logo)[:50]}...")
    
    print(f"[Logo Analysis] Completed {comparison_count} comparisons, best score: {best_score:.3f}")
    return best_score

def compare_logo_lists(main_logos, phish_logos, compare_func=compare_logo_hybrid):
    """
    Compare two lists of loaded logo images and return best similarity
    Args:
        main_logos: List of logo dictionaries with 'image' key
        phish_logos: List of logo dictionaries with 'image' key
        compare_func: Comparison function to use
    Returns:
        dict: Best match info with score and source details
    """
    best_score = 0.0
    best_match = {
        'score': 0.0,
        'main_logo': None,
        'phish_logo': None,
        'main_index': -1,
        'phish_index': -1
    }
    
    for main_logo_data in main_logos:
        for phish_logo_data in phish_logos:
            score = compare_func(main_logo_data['image'], phish_logo_data['image'])
            
            if score > best_score:
                best_score = score
                best_match = {
                    'score': score,
                    'main_logo': main_logo_data['source'],
                    'phish_logo': phish_logo_data['source'],
                    'main_index': main_logo_data['index'],
                    'phish_index': phish_logo_data['index']
                }
    
    return best_match