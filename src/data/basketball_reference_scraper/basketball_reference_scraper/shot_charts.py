import pandas as pd
from requests import get
from bs4 import BeautifulSoup
from datetime import datetime
import re

try:
    from utils import get_game_suffix
    from request_utils import get_wrapper
    from seasons import get_schedule
    from constants import TEAM_TO_TEAM_ABBR
except:
    from basketball_reference_scraper.utils import get_game_suffix
    from basketball_reference_scraper.request_utils import get_wrapper
    from basketball_reference_scraper.seasons import get_schedule
    from basketball_reference_scraper.constants import TEAM_TO_TEAM_ABBR


BASE_URL = "https://www.basketball-reference.com"

def get_location(s):
    l = s.split(';')
    top = float(l[0][l[0].index(':')+1:l[0].index('px')])
    left = float(l[1][l[1].index(':')+1:l[1].index('px')])
    x = left/500.0*50
    y = top/472.0*(94/2)
    return {'x': str(x)[:4] + ' ft', 'y': str(y)[:4] + ' ft'}

def get_description(s):
    match = re.match(r'(\d)[a-z]{2} quarter, (\S*) remaining<br>(.*) \b(missed|made) (\d)-pointer from (\d*) ft', s)
    d = {}
    if match:
        groups = match.groups()
        d['QUARTER'] = int(groups[0])
        d['TIME_REMAINING'] = groups[1]
        d['PLAYER'] = groups[2]
        d['MAKE_MISS'] = 'MAKE' if groups[3]=='made' else 'MISS'
        d['VALUE'] = int(groups[4])
        d['DISTANCE'] = groups[5] + ' ft'
    return d


def get_shot_chart(date, team1, team2):
    date = pd.to_datetime(date)
    suffix = f'/{date:%Y%m%d}0{team1}.html'
    r = get_wrapper(BASE_URL+f'/boxscores/shot-chart{suffix}')
    if r.status_code==200:
        soup = BeautifulSoup(r.content, 'html.parser')
        shot_chart1_div = soup.find('div', attrs={'id': f'shots-{team1}'})
        shot_chart2_div = soup.find('div', attrs={'id': f'shots-{team2}'})
        df1 = pd.DataFrame()
        for div in shot_chart1_div.find_all('div'):
            if 'style' not in div.attrs or 'tip' not in div.attrs:
                continue
            location = get_location(div.attrs['style'])
            description = get_description(div.attrs['tip'])
            shot_d = {**location, **description}
            shot_df = pd.DataFrame.from_dict([shot_d])
            df1 = pd.concat([df1, shot_df], ignore_index=True)
        df1 = df1.reset_index()
        df1 = df1.drop(['index'], axis=1)
        df2 = pd.DataFrame()
        for div in shot_chart2_div.find_all('div'):
            if 'style' not in div.attrs or 'tip' not in div.attrs:
                continue
            location = get_location(div.attrs['style'])
            description = get_description(div.attrs['tip'])
            shot_d = {**location, **description}
            shot_df = pd.DataFrame.from_dict([shot_d])
            df2 = pd.concat([df2, shot_df], ignore_index=True)
        df2 = df2.reset_index()
        df2 = df2.drop(['index'], axis=1)

        return {f'{team1}': df1, f'{team2}': df2}
    else:
        raise ConnectionError('Request to basketball reference failed')

def get_all_shot_charts(start_year, end_year):
    games = pd.concat(
        [get_schedule(year, playoffs=playoffs)
        for year in range(start_year, end_year + 1)
        for playoffs in (False, True)],
        ignore_index=True).drop_duplicates(["DATE", "HOME", "VISITOR"])
    frames = []
    for game in games.itertuples(index=False):
        charts = get_shot_chart(
            game.DATE,
            TEAM_TO_TEAM_ABBR[game.HOME.upper()],
            TEAM_TO_TEAM_ABBR[game.VISITOR.upper()],
        )
        frames.append(
            pd.concat(charts.values(), ignore_index=True)
            .assign(DATE=game.DATE)
        )

    return pd.concat(frames, ignore_index=True)[[
        "DATE", "x", "y", "QUARTER", "TIME_REMAINING",
        "PLAYER", "MAKE_MISS", "VALUE", "DISTANCE"]]