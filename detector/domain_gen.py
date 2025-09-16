def generate_typosquats(domain, keyword=""):
    if '.' not in domain:
        print("Invalid domain format. Use format like 'google.com' or 'nu.edu.pk'")
        return []

    # Split name and TLD properly
    parts = domain.split(".")
    if len(parts) < 2:
        print("Invalid domain format.")
        return []

    name = parts[0]
    tld = ".".join(parts[1:])  # everything after the first dot

    variants = set()

    # 1. Insertion of same character
    for i in range(len(name)):
        typo = name[:i] + name[i] + name[i:] + "." + tld
        variants.add(typo)

    # 2. Deletion of character
    for i in range(len(name)):
        typo = name[:i] + name[i+1:] + "." + tld
        variants.add(typo)

    # 3. Swapping adjacent characters
    for i in range(len(name) - 1):
        chars = list(name)
        chars[i], chars[i+1] = chars[i+1], chars[i]
        typo = "".join(chars) + "." + tld
        variants.add(typo)

    # 4. Homoglyph replacement
    homoglyphs = {'o': '0', 'l': '1', 'e': '3', 'a': '@', 'i': '1', 'g': '9'}
    for i in range(len(name)):
        if name[i] in homoglyphs:
            typo = name[:i] + homoglyphs[name[i]] + name[i+1:] + "." + tld
            variants.add(typo)

    # 5. Change TLD (if the name is globally known)
    alt_tlds = ["com", "net", "org", "co", "edu", "gov"]
    for alt in alt_tlds:
        if alt != tld:  # avoid duplicating the original
            variants.add(name + "." + alt)

    # 6. Append/prepend keyword
    if keyword:
        variants.add(keyword + name + "." + tld)
        variants.add(name + keyword + "." + tld)
        variants.add(name + "-" + keyword + "." + tld)
        variants.add(keyword + "-" + name + "." + tld)

    return list(variants)
