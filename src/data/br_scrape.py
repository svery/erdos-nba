import pandas as pd
from pathlib import Path
from datetime import date
import asyncio
import config
from basketball_reference_scraper.utils import get_active_players
from basketball_reference_scraper.players import get_game_logs
from basketball_reference_scraper.playerdict import PLAYERKEY

# config
start_year = config.START_YEAR
end_year = config.END_YEAR
keep_cols = ["NAME", "URL", "DATE", "TEAM", "OPPONENT", "MP", "FGA", "FTA", "DRB", "ORB", "AST", "STL", "BLK", "PF"]

def get_year_game_data(year):
    # inactive players page cause too many issues
    # so we count players active each year separately
    # also, each year is like 2hrs so it's just nicer to save each year separately
    players_url_list = get_active_players(year)
    df = pd.concat([logs.assign(NAME=PLAYERKEY[url], URL=url)[keep_cols]
                    for url in players_url_list
                    if not (logs := get_game_logs(url, year)).empty],
                    ignore_index=True,)
    return df

if __name__ == "__main__":
    for year in range(start_year, end_year+1):
        print(year)
        gamedata = Path(f"gamedata_{year}.csv")
        df = get_year_game_data(year)
        df.to_csv(gamedata, index=False)
    #df2 = get_all_shot_charts(start_year, end_year)
    #df2.to_csv(shotcharts, index=False)
    # depreciated: shot charts are much better scraped from nba.com