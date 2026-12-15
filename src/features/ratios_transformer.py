import pandas as pd

ratio_cols = ["FGA", "FTA", "DRB", "ORB", "AST", "STL", "BLK", "PF",
              "SHOTS_MADE", "TOUCHES", "DRIVES", "OFFENSIVE_FOULS", "CHARGES_DRAWN",
              "DIST_MILES"]

def per_minute(df, cols):
    for col in cols:
        df[f"{col}_PER_MIN"] = df[col] / df["Minutes"].where(df["Minutes"] > 0)
    df = df.rename(columns={"DIST_MILES_PER_MIN": "SPEED"}) # nicer name
    return df

def dist_ratio(df):
    df["OFFENSIVE_RATIO"] = df["DIST_MILES_OFF"] / df["DIST_MILES"].where(df["DIST_MILES"] > 0)
    return df