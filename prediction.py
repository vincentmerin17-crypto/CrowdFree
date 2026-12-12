def estimate_wait(people_waiting, people_served_per_minute):
    if people_served_per_minute <= 0:
        return 0
    return round((people_waiting / people_served_per_minute) * 3)

def recommend_counter(counters):
    if not counters:
        return None
    # A simple anti-herding rule: choose the lowest projected wait,
    # with a small penalty for already popular counters.
    ranked = []
    for c in counters:
        projected = (c["waiting"] + 1) / max(c["rate"], 0.1)
        score = projected + c["waiting"] * 0.15
        ranked.append((score, c))
    return min(ranked, key=lambda x: x[0])[1]
