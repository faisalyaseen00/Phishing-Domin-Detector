def compare_tags(main_tags, phish_tags):
    def normalize(counter):
        total = sum(counter.values())
        return {k: v / total for k, v in counter.items()} if total > 0 else {}

    norm_main = normalize(main_tags)
    norm_phish = normalize(phish_tags)
    all_tags = set(norm_main.keys()) | set(norm_phish.keys())
    tag_score = sum(min(norm_main.get(tag, 0), norm_phish.get(tag, 0)) for tag in all_tags)
    return tag_score / len(all_tags) if all_tags else 0.0