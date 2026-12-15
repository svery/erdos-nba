import time
import config
import pandas as pd
from pathlib import Path
from nba_api.stats.endpoints import playerindex, commonplayerinfo, shotchartdetail, leaguedashptstats, leaguedashplayerstats, leaguehustlestatsplayer
from nba_api.stats.static import teams
from nba_api.stats.static import players
from curl_cffi import requests as cr
from nba_api.stats.library.http import NBAStatsHTTP

session = cr.Session(impersonate="chrome120")
session.get("https://www.nba.com/stats/", timeout=20)  # warmup
NBAStatsHTTP.get_session = lambda self: session
headers = {
"Host": "stats.nba.com",
"Connection": "keep-alive",
"Accept": "application/json, text/plain, /",
"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
"Referer": "https://www.nba.com/",
"Origin": "https://www.nba.com",
"x-nba-stats-origin": "stats",
"x-nba-stats-token": "true",
"Accept-Language": "en-US,en;q=0.9"
}

# config
# shotcharts = Path("shotcharts.csv")
start_year = config.START_YEAR
end_year = config.END_YEAR
rename_cols = {"GAME_DATE": "DATE", "PLAYER_NAME": "NAME", "TEAM_NAME": "TEAM"}

def get_shot_stats(shots):
    stats = shots.groupby(["GAME_DATE", "PLAYER_ID", "PLAYER_NAME", "TEAM_NAME"], as_index=False).agg(
        SHOTS_MADE=("SHOT_MADE_FLAG", "sum"),
        MAX_DISTANCE=("SHOT_DISTANCE", "max"),
        AVERAGE_DISTANCE=("SHOT_DISTANCE", "mean"),
    )
    stats["GAME_DATE"] = pd.to_datetime(stats["GAME_DATE"], format="%Y%m%d")
    return stats.rename(columns=rename_cols)

def get_tracking_stats(season, season_type, dates):
    # unfortunately, charges / fouls access a completely different page from player game stats and all different from shot charts
    # so every game needs to be requested four times
    dfs = []
    for date in dates:
        d = date.strftime("%m/%d/%Y")
        touches, drives, speed = [leaguedashptstats.LeagueDashPtStats(
            pt_measure_type=m, 
            player_or_team="Player", 
            per_mode_simple="PerGame",
            season=season, 
            season_type_all_star=season_type,
            date_from_nullable=d, 
            date_to_nullable=d, 
            headers=headers
            ).get_data_frames()[0]
            for m in ("Possessions", "Drives", "SpeedDistance")]
        hustle = leaguehustlestatsplayer.LeagueHustleStatsPlayer(
            per_mode_time="PerGame",
            season=season,
            season_type_all_star=season_type,
            date_from_nullable=d,
            date_to_nullable=d,
            headers=headers
            ).get_data_frames()[0]
        viol = leaguedashplayerstats.LeagueDashPlayerStats(
            measure_type_detailed_defense="Violations",
            per_mode_detailed="PerGame",
            season=season,
            season_type_all_star=season_type,
            date_from_nullable=d,
            date_to_nullable=d,
            headers=headers
            ).get_data_frames()[0]
        dfs.append(touches[["PLAYER_ID", "PLAYER_NAME", "TOUCHES"]]
                   .merge(drives[["PLAYER_ID", "DRIVES"]], on="PLAYER_ID", how="outer")
                   .merge(speed[["PLAYER_ID", "DIST_MILES"]], on="PLAYER_ID", how="outer")
                   .merge(hustle[["PLAYER_ID", "CHARGES_DRAWN"]], on="PLAYER_ID", how="outer")
                   .merge(viol[["PLAYER_ID", "OFFENSIVE_FOULS"]], on="PLAYER_ID", how="outer")
                   .assign(DATE=date))
        time.sleep(6)
    return pd.concat(dfs, ignore_index=True).rename(columns=rename_cols)

def get_all_ball_stats(year):
    # best way to get these is by filtering dates, accessing the page for the game 
    # and going from there to the player tracking stats
    dfs = []
    for season_type in ("Regular Season", "Playoffs"):
        season_dfs = []
        season = f"{year-1}-{(year) % 100:02d}"
        for team in teams.get_teams():
            shots = shotchartdetail.ShotChartDetail(
                team_id=team["id"],
                player_id=0,
                context_measure_simple="FGA",
                season_nullable=season,
                season_type_all_star=season_type,
                headers=headers,
            ).shot_chart_detail.get_data_frame()
            if not shots.empty:
                season_dfs.append(get_shot_stats(shots))
            time.sleep(6)
        if season_dfs:
            stats = pd.concat(season_dfs, ignore_index=True)
            if year >= 2014:  # tracking data starts in 2013-14
                tracking = get_tracking_stats(season, season_type, stats["DATE"].drop_duplicates())
                # every game has at least one shot, so this is fine (else there's no tracking data anyway)
                stats = (stats.drop(columns=["NAME"]).merge(tracking, on=["DATE", "PLAYER_ID"], how="outer"))
            dfs.append(stats)
    return pd.concat(dfs, ignore_index=True)

players_df = playerindex.PlayerIndex(historical_nullable=1).get_data_frames()[0]
def get_position_data(playerid):
    return players_df.loc[players_df["PERSON_ID"] == playerid, "POSITION"].iloc[0]

if __name__ == "__main__":
    for year in range(start_year, end_year + 1):
        print(year)
        shotcharts = Path(f"shotchart_{year}.csv")
        df = get_all_ball_stats(year)
        df["POSITION"] = df["PLAYER_ID"].apply(get_position_data)
        df.to_csv(shotcharts, index=False)