def compare_simhash(main_simhash, phish_simhash):
    try:
        dist = bin(int(main_simhash, 16) ^ int(phish_simhash, 16)).count('1')
        return 1 - min(dist / 64, 1)
    except Exception:
        return 0.0