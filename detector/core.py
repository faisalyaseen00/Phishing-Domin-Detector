from .web_scrappar import get_html
from .domain_gen import generate_typosquats
from .dns_checker import get_live_domain_parallel
from .report_gen import save_report
from .ssl_certification import check_ssl_certificate
from .who_is import get_info
from .check_similarity import compare_sites
from database import save_comparison_score, get_saved_score
import datetime

def run_detector(domain: str, keyword: str, mode: str = "normal") -> str:
    domain_generated = generate_typosquats(domain, keyword)
    dns_result = get_live_domain_parallel(domain_generated)

    results = []

    # Check which scores are cached in normal mode
    cached_scores = {}
    missing_domains = []
    if mode == "normal":
        for suspicious_domain in dns_result.keys():
            existing = get_saved_score(domain, suspicious_domain)
            if existing:
                cached_scores[suspicious_domain] = existing
            else:
                missing_domains.append(suspicious_domain)

        # If all are cached, just use the cache and return
        if not missing_domains:
            print("[CACHE] All data is cached. Skipping HTML collection.")
            for suspicious_domain, ip in dns_result.items():
                scores = cached_scores[suspicious_domain]
                ssl_info = check_ssl_certificate(suspicious_domain)
                whois_info = get_info(suspicious_domain)
                results.append({
                    "domain": suspicious_domain,
                    "ip": ip,
                    "ssl_valid": ssl_info["valid"],
                    "ssl_issuer": ssl_info["issuer"],
                    "registrar": whois_info["registrar"],
                    "reg_date": whois_info["reg_date"],
                    "email": whois_info["email"],
                    "country": whois_info["country"],
                    "similarity": scores["final_score"],
                    "tag_score": scores["tag_score"],
                    "css_score": scores["css_score"],
                    "simhash_score": scores["simhash_score"],
                    "ssim_score": scores["ssim_score"],
                    "logo_score": scores["logo_score"],
                    "text_jaccard_score": scores["text_jaccard_score"]
                })
            report_path = f"{domain}_phishing_report.csv"
            save_report(results, keyword, filename=report_path)
            return report_path, results

    # If not all cached (in normal mode), or in non-normal mode: fetch fresh data for missing/all
    ori_tag, ori_hash, ori_simhash, ori_screenshot, ori_image, ori_visible_text , ori_brandname = get_html(domain)
    if ori_tag is None:
        print(f"[ERROR] Could not fetch original domain HTML: {domain}")
        return "Error: Could not connect to original domain", []

    for suspicious_domain, ip in dns_result.items():
        do_live = (mode != "normal") or (suspicious_domain in missing_domains)
        scores = None
        if do_live:
            pish_tag, pish_hash, phish_simhash, pish_screenshot, pish_image, pish_visible_text, pish_brand_name = get_html(suspicious_domain)
            if pish_tag is None:
                print(f"[WARN] Skipping {suspicious_domain}, couldn't fetch HTML.")
                # fallback to cache if available
                if mode == "normal":
                    scores = cached_scores.get(suspicious_domain)
                if not scores:
                    continue
            else:
                sim_score, tag_score, css_score, simhash_score, ssim_score, logo_score, text_jaccard_score, brand_namescore = compare_sites(
                    (ori_tag, ori_hash, ori_simhash, ori_screenshot, ori_image, ori_visible_text, ori_brandname),
                    (pish_tag, pish_hash, phish_simhash, pish_screenshot, pish_image, pish_visible_text, pish_brand_name)
                )
                scores = {
                    "final_score": sim_score,
                    "tag_score": tag_score,
                    "css_score": css_score,
                    "simhash_score": simhash_score,
                    "ssim_score": ssim_score,
                    "logo_score": logo_score,
                    "text_jaccard_score": text_jaccard_score
                }
                save_comparison_score(domain, suspicious_domain, scores)
        else:
            scores = cached_scores.get(suspicious_domain)
            if not scores:
                continue

        ssl_info = check_ssl_certificate(suspicious_domain)
        whois_info = get_info(suspicious_domain)
        results.append({
            "domain": suspicious_domain,
            "ip": ip,
            "ssl_valid": ssl_info["valid"],
            "ssl_issuer": ssl_info["issuer"],
            "registrar": whois_info["registrar"],
            "reg_date": whois_info["reg_date"],
            "email": whois_info["email"],
            "country": whois_info["country"],
            "similarity": scores["final_score"],
            "tag_score": scores["tag_score"],
            "css_score": scores["css_score"],
            "simhash_score": scores["simhash_score"],
            "ssim_score": scores["ssim_score"],
            "logo_score": scores["logo_score"],
            "text_jaccard_score": scores["text_jaccard_score"]
        })

    report_path = f"{domain}_phishing_report.csv"
    save_report(results, keyword, filename=report_path)
    return report_path, results
