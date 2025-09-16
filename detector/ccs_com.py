def compare_css(main_css, phish_css):
    css_inter = len(set(main_css) & set(phish_css))
    css_union = len(set(main_css) | set(phish_css))
    return css_inter / css_union if css_union != 0 else 0.0
