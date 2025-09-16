from .tag_com import compare_tags
from .ccs_com import compare_css
from .simhash_com import compare_simhash
from .screenshot_com import compare_screenshot_ssim
from .cnn_logo_compare import compare_logo_robust, best_logo_similarity
from .cnn_logo_compare import compare_logo_cnn, compare_logo_hybrid
from .text_com import compare_text_advanced
from .brandname_com import compare_brand_name
from .screen_logo import compare_screenshot_logos

def compare_sites(main_data, phish_data):
    (main_tags, main_css, main_simhash, main_img, main_logo, main_text, mainbrandname) = main_data
    (phish_tags, phish_css, phish_simhash, phish_img, phish_logo, phish_text, phishbrandname) = phish_data
    
    tag_score = compare_tags(main_tags, phish_tags)
    css_score = compare_css(main_css, phish_css)
    sim_score = compare_simhash(main_simhash, phish_simhash)
    ssim_score = compare_screenshot_ssim(main_img, phish_img)
    
    # === ENHANCED LOGO DETECTION SYSTEM ===
    print(f"\n[LOGO DETECTION] Starting multi-method logo analysis...")
    
    # Method 1: Screenshot-based logo detection (best for copy-paste)
    screenshot_logo_score , logo_details = compare_screenshot_logos(main_img, phish_img)
    if "error" in logo_details:
        print("[LOGO DETECTION] Skipped:", logo_details["error"])
    # Method 2: Traditional URL-based methods (with safety checks)
    if main_logo and phish_logo:
        logo_traditional = best_logo_similarity(main_logo, phish_logo, compare_logo_robust)
        logo_cnn = best_logo_similarity(main_logo, phish_logo, compare_logo_cnn)
        logo_hybrid = best_logo_similarity(main_logo, phish_logo, compare_logo_hybrid)
    else:
        logo_traditional = logo_cnn = logo_hybrid = 0.0
        print(f"[LOGO DETECTION] ⚠️  No logo URLs found, using screenshot-based detection only")
    
    # Method 3: Add exact match detection for copy-paste scenarios
    exact_match_score = detect_exact_logo_match(main_img, phish_img)
    
    # === INTELLIGENT LOGO SCORE FUSION ===
    all_logo_scores = [
        ('screenshot_regions', screenshot_logo_score),
        ('traditional_extraction', logo_traditional),
        ('cnn_extraction', logo_cnn),
        ('hybrid_extraction', logo_hybrid),
        ('exact_match', exact_match_score)
    ]
    
    # Find the best performing method
    best_method, best_logo_score = max(all_logo_scores, key=lambda x: x[1])
    
    # Special handling for exact matches (copy-paste detection)
    if exact_match_score > 0.85:
        best_logo_score = min(1.0, exact_match_score * 1.15)  # Boost exact matches
        print(f"[LOGO DETECTION] 🚨 EXACT LOGO MATCH DETECTED: {exact_match_score:.3f}")
        print(f"[LOGO DETECTION] 🎯 Potential logo theft/copy-paste scenario!")
    
    # Use weighted average of top 2 methods for robustness
    sorted_scores = sorted([score for _, score in all_logo_scores], reverse=True)
    if len(sorted_scores) >= 2:
        final_logo_score = 0.7 * sorted_scores[0] + 0.3 * sorted_scores[1]
    else:
        final_logo_score = best_logo_score
    
    print(f"[LOGO DETECTION] Method scores:")
    for method, score in all_logo_scores:
        print(f"  🔸 {method:<20}: {score * 100:.2f}%")
    print(f"[LOGO DETECTION] Best method: {best_method} ({best_logo_score * 100:.2f}%)")
    print(f"[LOGO DETECTION] Final logo score: {final_logo_score * 100:.2f}%")
    
    # === TEXT AND BRAND ANALYSIS ===
    text_score = compare_text_advanced(main_text, phish_text)
    brandname_result = compare_brand_name(mainbrandname, phishbrandname)
    brandname_score = brandname_result["final_score"]
    
    # === DYNAMIC WEIGHT ADJUSTMENT ===
    # Increase logo weight if exact match detected (copy-paste scenario)
    if exact_match_score > 0.8:
        logo_weight = 0.25  # Increased importance for exact matches
        ssim_weight = 0.25  # Slightly reduce SSIM weight
        other_weights_factor = 0.5 / 0.65  # Adjust other weights proportionally
    else:
        logo_weight = 0.10  # Normal logo weight
        ssim_weight = 0.30  # Normal SSIM weight
        other_weights_factor = 1.0
    
    # Weighted final score with dynamic adjustment
    final_score = (
        0.1 * tag_score * other_weights_factor +
        0.15 * css_score * other_weights_factor +
        0.1 * sim_score * other_weights_factor +
        ssim_weight * ssim_score +
        logo_weight * final_logo_score +
        0.1 * text_score * other_weights_factor +
        0.1 * brandname_score * other_weights_factor
    )
    
    # === DETAILED REPORTING ===
    print(f"\n[THREAT SCORE BREAKDOWN]")
    print(f"  🔹 Tag Score              : {tag_score * 100:.2f}%")
    print(f"  🔹 CSS Score              : {css_score * 100:.2f}%")
    print(f"  🔹 Text Simhash           : {sim_score * 100:.2f}%")
    print(f"  🔹 Screenshot SSIM        : {ssim_score * 100:.2f}% (weight: {ssim_weight:.0%})")
    print(f"  🔹 Logo Score (Final)     : {final_logo_score * 100:.2f}% (weight: {logo_weight:.0%}) ⭐")
    print(f"    ├─ Screenshot Regions   : {screenshot_logo_score * 100:.2f}%")
    print(f"    ├─ Traditional Extract  : {logo_traditional * 100:.2f}%")
    print(f"    ├─ CNN Extract          : {logo_cnn * 100:.2f}%")
    print(f"    ├─ Hybrid Extract       : {logo_hybrid * 100:.2f}%")
    print(f"    └─ Exact Match          : {exact_match_score * 100:.2f}%")
    print(f"  🔹 Text Jaccard Sim       : {text_score * 100:.2f}%")
    print(f"  🔹 Brand Name Sim         : {brandname_score * 100:.2f}%")
    
    # Special alerts
    if final_logo_score > 0.8:
        print(f"  🚨 HIGH LOGO SIMILARITY ALERT: {final_logo_score * 100:.1f}%")
    if exact_match_score > 0.85:
        print(f"  🚨 LOGO THEFT DETECTED: {exact_match_score * 100:.1f}% exact match")
    
    print(f"\n[FINAL ASSESSMENT] Overall Similarity: {final_score * 100:.1f}%")
    
    return (round(final_score * 100, 2), tag_score, css_score, sim_score, 
            ssim_score, final_logo_score, text_score, brandname_score)

def detect_exact_logo_match(img1, img2):
    """
    Detect exact logo matches using template matching and pixel comparison
    Specifically designed for copy-paste scenarios
    """
    import cv2
    import numpy as np
    from skimage.metrics import structural_similarity as ssim
    
    try:
        # Convert to grayscale for processing
        if len(img1.shape) == 3:
            gray1 = cv2.cvtColor(img1, cv2.COLOR_RGB2GRAY)
        else:
            gray1 = img1
            
        if len(img2.shape) == 3:
            gray2 = cv2.cvtColor(img2, cv2.COLOR_RGB2GRAY)
        else:
            gray2 = img2
        
        best_score = 0.0
        
        # Multi-scale template matching
        scales = [0.5, 0.75, 1.0, 1.25, 1.5]
        
        for scale in scales:
            # Resize template
            if scale != 1.0:
                h, w = gray1.shape
                new_h, new_w = int(h * scale), int(w * scale)
                if new_h > 0 and new_w > 0 and new_h < gray2.shape[0] and new_w < gray2.shape[1]:
                    template = cv2.resize(gray1, (new_w, new_h))
                else:
                    continue
            else:
                template = gray1
            
            # Skip if template is larger than target
            if template.shape[0] >= gray2.shape[0] or template.shape[1] >= gray2.shape[1]:
                continue
            
            # Template matching
            result = cv2.matchTemplate(gray2, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)
            
            if max_val > best_score:
                best_score = max_val
                
                # If we found a very good match, also check SSIM for confirmation
                if max_val > 0.8:
                    y, x = max_loc[1], max_loc[0]
                    h, w = template.shape
                    matched_region = gray2[y:y+h, x:x+w]
                    
                    try:
                        ssim_score, _ = ssim(template, matched_region, full=True)
                        # Combine template matching and SSIM
                        combined_score = 0.6 * max_val + 0.4 * max(0, ssim_score)
                        best_score = max(best_score, combined_score)
                    except:
                        pass
        
        return min(1.0, best_score)
        
    except Exception as e:
        print(f"[EXACT MATCH ERROR] {e}")
        return 0.0