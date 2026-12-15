from requests import get
from bs4 import BeautifulSoup
import pandas as pd
import unicodedata, unidecode
import os, pathlib
import re
from io import StringIO
from itertools import chain

try:
    from playerdict import PLAYERKEY
except:
    from basketball_reference_scraper.playerdict import PLAYERKEY

BASE_URL = "https://www.basketball-reference.com"
PLAYER_DICT = "playerdict.py"

try:
    from request_utils import get_wrapper
except:
    from basketball_reference_scraper.request_utils import get_wrapper

def get_game_suffix(date, team1, team2):
    r = get_wrapper(BASE_URL+'/boxscores/?month={date.month}&year={date.year}&day={date.day}')
    if r.status_code==200:
        soup = BeautifulSoup(r.content, 'html.parser')
        for table in soup.find_all('table', attrs={'class': 'teams'}):
            for anchor in table.find_all('a'):
                if 'boxscores' in anchor.attrs['href']:
                    if team1 in str(anchor.attrs['href']) or team2 in str(anchor.attrs['href']):
                        suffix = anchor.attrs['href']
                        return suffix
"""
    Helper function for inplace creation of suffixes--necessary in order
    to fetch rookies and other players who aren't in the /players
    catalogue. Added functionality so that players with abbreviated names
    can still have a suffix created.
"""
def create_last_name_part_of_suffix(potential_last_names):
    last_names = ''.join(potential_last_names)
    if len(last_names) <= 5:
        return last_names[:].lower()
    else:
        return last_names[:5].lower()

"""
    Amended version of the original suffix function: 

    No point to guess the suffixes since we already made a list of players.
    Added a lookup table (can be regenerated below in lookup_generator) to constants.py. 
    Massive file but worth it because bulk lookups is a pain.
"""
def get_player_suffix(name):
    
    normalized_name = unidecode.unidecode(unicodedata.normalize('NFD', name).encode('ascii', 'ignore').decode("utf-8"))
    return PLAYERKEY[normalized_name]


def remove_accents(name, team, season_end_year):
    alphabet = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXZY ')
    if len(set(name).difference(alphabet))==0:
        return name
    r = get_wrapper(BASE_URL+'/teams/{team}/{season_end_year}.html')
    team_df = None
    best_match = name
    if r.status_code==200:
        soup = BeautifulSoup(r.content, 'html.parser')
        table = soup.find('table')
        team_df = pd.read_html(StringIO(str(table)))[0]
        max_matches = 0
        for p in team_df['Player']:
            matches = sum(l1 == l2 for l1, l2 in zip(p, name))
            if matches>max_matches:
                max_matches = matches
                best_match = p
    return best_match

def lookup_generator():
    # generates a dict of {url : player}
    r = get_wrapper(BASE_URL+'/players/')
    if r.status_code == 200:
        soup = BeautifulSoup(r.content, 'html.parser')
        player_pages = map(lambda link: link["href"],
            soup.find_all("a", href=re.compile(r"^/players/[a-z]/$")))
        players = {link["href"]: unidecode.unidecode(link.get_text(strip=True))
            for page in player_pages
            for link in BeautifulSoup(get_wrapper(BASE_URL + page).content, 'html.parser')
            .select('#players tbody a[href^="/players/"]')
        }
        lookup = dict(sorted(players.items(), key=lambda item: item[0]))
        with open(PLAYER_DICT, "w") as file:
            file.write(f"PLAYERKEY = {lookup}\n")

def update_br_names():
    lookup = PLAYERKEY
    names = sorted(lookup.values())
    path = os.path.join(os.path.dirname(__file__), 'br_names.txt')
    with open("br_names.txt", "w") as file:
        file.write("\n".join(names))

def get_active_players(year):
    # year is the year at the end of the season (so end_year 2026 means 2025--2026 season)
    player_links = BeautifulSoup(get_wrapper(f"{BASE_URL}/leagues/NBA_{year}_totals.html").content.decode("utf-8")
                            , "html.parser").select('table tbody a[href^="/players/"]')
    return sorted(list(set(a["href"] for a in player_links)))

