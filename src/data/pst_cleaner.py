import pandas as pd
import re
import config
from name_match import clean_names

# config
start_year = config.START_YEAR
end_year = config.END_YEAR
injuries = "injuries.csv"
player_list = "player_list.py"
out = "injuries_cleaned.csv"

def process_names(df):
    # preprocess to match names to br url as the default reference
    # hand correct everything that doesn't match immediately and add to the player dict
    # hand processed exclude list of people who are not actually players (rookie, coaches etc)
    exclude = ["• John Wallace", "• Steve Clifford", "• Steve Kerr", "• Tyronn Lue",
               "• Yakuba Ouattara / Billy Ouattara", "• Kenny Wooten", "• Alex Toohey",
               "• Nikola Djurisic", "• Thomas Sorber", "• Jaylin Galloway", "• Tristan da Silva",
               "• Trevon Bluiett", "• Nick Nurse", "• Tamar Bates", "• Matt Janning", 
               "• Joe Alexander", "• Terrico White", "• Da'Sean Butler", "• Robert Vaden", 
               "• Magnum Rolle", "• Courtney Simpson", "• Patric Young", "• Eric Griffin", 
               "• Mike Young", "• Marion Hillard", "• Daulton Hommes", "• Malik Ellison",
               ]
    df = df[~df["NAME"].isin(exclude)] 
    df["URL"] = df["NAME"].str[2:].apply(clean_names)
    # all instances seem to be repeated reports of the same injury
    # this doesn't remove repeated reports on another day!
    return df

def clean_pst():
    # rename cols
    df = pd.read_csv(injuries)
    df['NAME'] = df["Acquired"].str.cat(df["Relinquished"], na_rep="")
    df = df.drop(columns=['Acquired', 'Relinquished'])
    df = df.rename(columns={"Date": "DATE", "Team": "TEAM", "Notes": "INJURY_UPDATE"})
    df = process_names(df)
    df.to_csv(out, index=False)