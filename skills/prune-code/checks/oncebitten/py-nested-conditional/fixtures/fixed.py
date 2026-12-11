def label(score):
    if score > 80:
        return "high"
    return "mid" if score > 40 else "low"
