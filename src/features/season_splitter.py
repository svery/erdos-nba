import pandas as pd 
import numpy as np

# config
in_csv="main_processed.csv"
out_test = "main_processed_test.csv"
out_train = "main_processed_train.csv"
df = pd.read_csv(in_csv)



def walk_forward(df, initial_season=5):
    # implementation of walk forward splitting
    seasons = np.sort(df['SEASON'].unique())
    n = len(seasons)
    splits = []

    for i in range(initial_season, n):
        window = df[df['SEASON'].isin(seasons[0:i])]
        val = df[df['SEASON'].isin(seasons[i:i+1])]

        splits.append((window, val))

    return splits