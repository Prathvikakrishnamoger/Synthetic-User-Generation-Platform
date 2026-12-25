"""Analysis: ratings and patterns."""
import pandas as pd


def sentiment(rating: int) -> str:
    return "Positive" if rating >= 4 else "Neutral" if rating == 3 else "Negative"


def summarise(results: list[dict]) -> dict:
    df = pd.DataFrame(results)
    df["sentiment"] = df["rating"].apply(sentiment)
    concerns = df.loc[df["concern"].str.strip().str.lower().str.rstrip(".") != "none", "concern"]
    return {
        "responses": len(df),
        "average": round(float(df["rating"].mean()), 2),
        "positive_pct": round(100 * float((df["sentiment"] == "Positive").mean())),
        "by_segment": df.groupby("segment")["rating"].mean().round(2),
        "sentiment": df["sentiment"].value_counts(),
        "concerns": concerns.value_counts().head(5),
        "table": df,
    }
