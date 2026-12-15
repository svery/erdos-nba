import pandas as pd
import re
import config
from unidecode import unidecode
from basketball_reference_scraper.utils import get_active_players
from basketball_reference_scraper.playerdict import PLAYERKEY
from player_list import PLAYERS

# config
start_year = config.START_YEAR
end_year = config.END_YEAR
injuries = "injuries.csv"
player_list = "player_list.py"
out = "injuries_cleaned.csv"

def relevant_players_list():
    # use BR-api to generate a lookup list of players we care about
    # (reverse dictionary of PLAYERKEY but smaller)
    # unfortunately, we have two Chris Johnsons during this period
    players_urls = set()
    for year in range(start_year, end_year + 1):
        players_urls.update(get_active_players(year))
    players_urls -= {"/players/j/johnsch03.html", "/players/j/johnsch04.html"}
    players = {re.sub(r'\.', '', unidecode(PLAYERKEY[url])): url for url in players_urls}
    with open(player_list, "w") as file:
        file.write(f"PLAYERS = {players}")

hand_correct = {"D.J. Augustine": "/players/a/augusdj01.html",
                "Vitor Faverani": "/players/f/favervi01.html",
                "Chris Johnson": "/players/j/johnsch03.html", # for pst, not nba.com
                "Cui Cui": "/players/c/cuiyo01.html",
                "Roy Devyn Marble": "/players/m/marblde01.html",
                "Ogugua Anunoby": "/players/a/anunoog01.html",
                "Nolan Traore": "/players/t/traorno01.html",
                "Frank Mason": "/players/m/masonfr01.html",
                "G.G. Jackson": "/players/j/jacksgg01.html",
                "GG Jackson": "/players/j/jacksgg01.html",
                "Ruben Nembhard Jr.": "/players/n/nembhrj01.html",
                "Nikola Topic": "/players/t/topicni01.html",
                "Xavier Tillman":"/players/t/tillmxa01.html",
                "Adama Bal": "/players/b/balad01.html",
                "Cam Reynolds": "/players/r/reynoca01.html",
                "Glen Rice": "/players/r/ricegl02.html",
                "Jeffery Taylor": "/players/t/tayloje03.html",
                "Pooh Jeter": "/players/j/jetereu01.html",
                "Ronald Holland II": "/players/h/hollaro01.html",
                "Tristan da Silva": "/players/d/dasiltr01.html",
                "Matt Hurt": "/players/h/hurtma01.html",
                "Nate Mensah": "/players/m/mensana01.html",
                "Brandon Boston": "/players/b/bostobr01.html",
                "Hamady Ndiaye": "/players/n/ndiayha01.html",
                "Mitchell Creek": "/players/c/creekmi01.html",
                "Vincent Hunter": "/players/h/huntevi01.html",
                "Vincent Edwards": "/players/e/edwarvi01.html",
                "Darius Brown": "/players/b/brownda04.html"}

def clean_names(namestr):
    # no fuzzy lookups because it's burned us
    # hand correct the unclear cases
    names = re.sub(r'\([^)]*\)', '', namestr).split("/")
    for name in names:
        n = unidecode(name.strip())
        if n in hand_correct:
            return hand_correct[n]
        if n in PLAYERS:
            return PLAYERS[n]
        # try removing periods
        n = re.sub(r'\.', '', n)
        if n in PLAYERS:
            return PLAYERS[n]
        # try removing suffix
        n = ' '.join(n.split()[:-1])
        if n in PLAYERS:
            return PLAYERS[n]
    print(namestr)
    return "*"