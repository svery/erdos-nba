import pandas as pd
import numpy as np

def outcome(rows, season_end):
    # find the number of games missed after an injury
    # or if the entire season is skipped, mark them as out of season
    # note if someone gets taken out for the season near the end (within 10 days), 
    # we do not count them as being taken out for the season
    # also returns a bool for whether the player is seen again
    # note if someone was taken out of the last season in the df, we mark them as returned for now
    # (so we only say they did not return if they missed an entire season)
    # added this label so we can change the outcome as we walk forward
    missed = 0
    last_season = season_end.index.max()
    for n, row in enumerate(rows):
        if n > 0 and row.PLAYED:
            return (missed, True) if row.SEASON == rows[0].SEASON or season_end[rows[0].SEASON] - rows[0].DATE < pd.Timedelta(days=10) else ("out for season, returned", True)
        missed += row.MISSED
    return ("out for season, did not return", False) if rows[0].SEASON < last_season else ("out for season, returned", False)

def add_injury_outcome(df, as_of=None):
    # adds outcome of injury to table
    if as_of:
        df = df[df["SEASON"] <= as_of]
    season_end = df.groupby("SEASON")["DATE"].max()
    df = df.assign(GAMES_MISSED=None, RETURN_SIGHTED=None)
    for url, player in df.groupby("URL"):
        rows = list(player.sort_values("DATE").itertuples())
        for n, row in enumerate(rows):
            if row.INJURY:
                df.at[row.Index, "GAMES_MISSED"], df.at[row.Index, "RETURN_SIGHTED"] = outcome(rows[n:], season_end)
    return df

def mark_severity(df):
    # classifies the severity of the injury from the outcome
    cats = ["<=2 games missed", "3-5 games missed", "6-10 games missed", ">10 games missed", "season-ending", "career-ending"]
    gm = df.loc[df["INJURY"], "GAMES_MISSED"]
    missed = pd.to_numeric(gm, errors="coerce")
    severity = np.select([missed <= 2, missed <= 5, missed <= 10, missed > 10, gm.eq("out for season, returned"), gm.eq("out for season, did not return")],cats,default=None)
    return df.assign(SEVERITY=pd.Series(severity, index=gm.index))

def build_outcome_labels(df, as_of=None):
    return mark_severity(add_injury_outcome(df, as_of))

def injury_next_days(df, days=7):
    # report 1 if there is an injury in the next x days (doesn't count injuries)
    # if we are at the end of the season then NaN (avoid skewing)
    d = df.sort_values(["URL", "DATE"])
    next_report = d["DATE"].where(d["INJURY"]).groupby(d["URL"]).bfill()
    window_end = d["DATE"] + pd.Timedelta(days=days - 1)
    season_end = d.groupby("SEASON")["DATE"].transform("max")
    out = (next_report <= window_end).astype(float).where(window_end <= season_end)
    return out.reindex(df.index)

def injury_info(df, days=7):
	df[f"INJURY_NEXT_{days}D"] = injury_next_days(df, days)
	return df

locations = ["abdomen", "arm", "back", "chest", "head/face", "foot", 
             "hand", "hip/groin", "leg", "shoulder", "spine", 
             "unspecified", "illness",]
locations_target = ["abdomen", "arm", "back", "chest", "head/face", "foot", 
             "hand", "hip/groin", "leg", "shoulder", "spine",]
sides = ["left", "right"]
limbs = ["arm", "hand", "leg", "foot"]

def injury_history(df):
    # returns a dict of previous injuries in records and one for this season
    # for limbs, specify side if possible
    loc = df["LOCATION"].str.lower()
    sided = loc.isin(limbs) & df["SIDE"].notna()
    loc = loc.mask(sided, df["SIDE"].str.lower() + " " + loc)

    hits = pd.get_dummies(loc.where(df["INJURY"]), dtype=int)
    career = hits.groupby(df["URL"]).cumsum() - hits
    season = hits.groupby([df["URL"], df["SEASON"]]).cumsum() - hits
    return df.assign(INJ_CAREER=career.to_dict("records"), INJ_SEASON=season.to_dict("records"))

def last_injury(df):
    # find last injury and days since it
    df = df.assign(DATE=pd.to_datetime(df["DATE"])).sort_values(["URL", "DATE"])
    inj_dates = df["DATE"].where(df["INJURY"].astype(bool))
    last_inj = inj_dates.groupby(df["URL"]).shift().groupby(df["URL"]).ffill()
    return df.assign(LAST_INJURY=last_inj.astype(object).fillna("none"),
                     DAYS_SINCE_INJURY=(df["DATE"] - last_inj).dt.days,)