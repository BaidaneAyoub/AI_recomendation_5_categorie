import pandas as pd

df=pd.read_csv(r"C:\Users\baida\OneDrive\Desktop\AI_recomendation\data\raw\series\series_raw.csv")
df.drop(columns=["imdb_id","series_id"],inplace=True)
df.dropna(subset="series_name", inplace=True)
df[["overview", "first_air_date","genres"]] = df[["overview", "first_air_date","genres"]].fillna("N/A")
df["popularity"] = df["popularity"].fillna(df["popularity"].mean())
df["vote_average"] = df["vote_average"].fillna(df["vote_average"].mean())
df.index.name = "index"
print(df.isna().sum())
df.to_csv(r"C:\Users\baida\OneDrive\Desktop\AI_recomendation\data\raw\series\clean_series.csv")

