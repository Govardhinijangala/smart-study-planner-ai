# Simple rule-based sentiment analyzer (no external libs).
# Scores: -1 (negative) ... +1 (positive). Neutral ~ 0.
POSITIVE = set(["good","easy","love","like","enjoy","understand","well","better","clear","confident"])
NEGATIVE = set(["hard","difficult","hate","struggle","confused","confusing","bad","weak","poor","panic","stressed","stress"])

def sentiment_score(text):
    if not text:
        return 0.0
    text = text.lower()
    # simple tokenization by non-alpha
    import re
    tokens = re.findall(r"[a-zA-Z]+", text)
    if not tokens:
        return 0.0
    pos = sum(1 for t in tokens if t in POSITIVE)
    neg = sum(1 for t in tokens if t in NEGATIVE)
    score = 0.0
    if pos + neg > 0:
        score = (pos - neg) / (pos + neg)
    # clamp between -1 and 1
    return max(-1.0, min(1.0, score))

def adjusted_weakness(weak_prob, feedback_text):
    # Combine model weak_prob (0..1) with negative sentiment multiplier
    s = sentiment_score(feedback_text)  # -1..1
    # If sentiment negative, increase effective weakness; if positive, decrease a bit
    # Map s (-1..1) to multiplier adjustment (-0.25 .. +0.25)
    adj = -s * 0.25
    effective = max(0.0, min(1.0, weak_prob + adj))
    return effective
