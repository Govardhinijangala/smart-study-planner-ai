import pandas as pd

RESOURCES_CSV = "assets/resources.csv"

def load_resources():
    return pd.read_csv(RESOURCES_CSV)

def recommend_for_subject(subject, top_k=3):
    df = load_resources()
    matches = df[df['subject'].str.lower() == subject.lower()]
    recs = matches.head(top_k).to_dict(orient='records')
    return recs

def recommend_based_on_tags(subject, tags, top_k=3):
    df = load_resources()
    tagset = set([t.strip().lower() for t in tags if t])
    def score_row(row):
        row_tags = set([t.strip().lower() for t in str(row['tags']).split(';') if t])
        return len(tagset & row_tags)
    df['score'] = df.apply(score_row, axis=1)
    df_sub = df[df['subject'].str.lower() == subject.lower()].copy()
    df_sub = df_sub.sort_values('score', ascending=False)
    return df_sub[df_sub['score']>0].head(top_k).to_dict(orient='records')
