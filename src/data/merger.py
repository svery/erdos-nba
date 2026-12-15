import pandas as pd
import re
import config
from name_match import clean_names
from basketball_reference_scraper.playerdict import PLAYERKEY

# config
start_year = config.START_YEAR
end_year = config.END_YEAR
injuries = "injuries_cleaned.csv"
gamedata = "gamedata.csv"
shotcharts = "shotcharts.csv"
misc = "misc_data.csv"
misc_out = "misc_out.csv"
out = "main.csv"

def merge_gamedatas():
    # merge the per-year gamedata files.
    dfs = [pd.read_csv(f"gamedata_{year}.csv") for year in range(start_year, end_year + 1)]
    df = pd.concat(dfs, ignore_index=True)
    df.to_csv(gamedata, index=False)

def merge_shotcharts():
    # merge the per-year shotchart files.
    # also standardize name to BR-api
    exclude = ["Trevon Scott"]
    dfs = [pd.read_csv(f"shotchart_{year}.csv") for year in range(start_year, end_year + 1)]
    df = pd.concat(dfs, ignore_index=True)
    df = df[~df["NAME"].isin(exclude)] 
    df["URL"] = df["NAME"].apply(clean_names)

    # Chris Johnsons need separate treatment
    chrises = [202419, 203187]
    chrisurls = {202419:"/players/j/johnsch03.html", 203187:"/players/j/johnsch04.html"}
    chrisrows = df["PLAYER_ID"].isin(chrises)
    df.loc[chrisrows, "URL"] = df.loc[chrisrows, "PLAYER_ID"].map(chrisurls)
    df.to_csv(shotcharts, index=False)

def merge_misc():
    # standardize name in misc data to BR-api
    df = pd.read_csv(misc)
    exclude = ["Trevon Scott"]
    df = df[~df["PLAYER_NAME"].isin(exclude)] 
    df["URL"] = df["PLAYER_NAME"].apply(clean_names)

    # Chris Johnsons need separate treatment
    chrises = [202419, 203187]
    chrisurls = {202419:"/players/j/johnsch03.html", 203187:"/players/j/johnsch04.html"}
    chrisrows = df["PLAYER_ID"].isin(chrises)
    df.loc[chrisrows, "URL"] = df.loc[chrisrows, "PLAYER_ID"].map(chrisurls)
    df = df.rename(columns={"GAME_DATE": "DATE"})
    df.to_csv(misc_out, index=False)

def merge_dfs():
    keep = ["NAME", "URL", "DATE", "TEAM", "OPPONENT", "MP", "FGA", "FTA", "DRB", "ORB", "AST", "STL", "BLK", "PF"]
    df1 = pd.read_csv(gamedata).dropna(subset=["DATE"]) # playoffs 1st row is empty... todo: fix this from get_game_logs
    df2 = pd.read_csv(shotcharts).drop(columns=["NAME", "TEAM"])
    df3 = pd.read_csv(injuries).drop(columns=["NAME", "TEAM"])
    merged = df1[keep].merge(df2, on=["URL", "DATE"], how="outer").merge(df3, on=["URL", "DATE"], how="outer")
    # put back names for injury rows that get name dropped
    merged["NAME"]=merged["NAME"].fillna(merged["URL"].map(PLAYERKEY))
    merged.to_csv(out, index=False)