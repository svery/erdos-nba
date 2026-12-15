import pandas as pd

def workload_to_date(df, stat_cols):
    # average workload in current season to date (not counting current game)
    played = df["PLAYED"]
    stats = df.loc[played, stat_cols].apply(pd.to_numeric, errors="coerce")
    player_season = [df.loc[played, "URL"], df.loc[played, "SEASON"]]
    player_season_all = [df["URL"], df["SEASON"]]
    avg = stats.groupby(player_season).expanding().mean().reset_index(level=[0, 1], drop=True)
    avg = avg.reindex(df.index).groupby(player_season_all).ffill()
    avg = avg.groupby(player_season_all).shift(1)
    avg = avg.add_suffix("_season_avg")

    # add # games played
    p = played.astype(int)
    avg["games_season"] = p.groupby(player_season_all).cumsum() - p
    return avg


def recent_workload(df, stat_cols, days=7):
    # average workload in recent x games (not counting current game)
    played = df["PLAYED"]
    stats = df.loc[played, stat_cols].apply(pd.to_numeric, errors="coerce")
    player_season = [df.loc[played, "URL"], df.loc[played, "SEASON"]]
    player_season_all = [df["URL"], df["SEASON"]]
    rolling_avg = stats.groupby(player_season).rolling(days, min_periods=1).mean().reset_index(level=[0, 1], drop=True)
    rolling_avg = rolling_avg.reindex(df.index).groupby(player_season_all).ffill()
    rolling_avg = rolling_avg.groupby(player_season_all).shift(1)
    rolling_avg = rolling_avg.add_suffix(f"_last{days}_avg")

    # add # games played
    p = played.astype(int)
    rolling_avg[f"games_last{days}"] = (p.groupby(player_season_all).cumsum() - p).clip(upper=days)
    return rolling_avg

def mark_abnormal_game(df, normal_game_bar=0.3, col="Minutes"):
    # a game in which the player plays less than normal_game_bar of their average time played (season to date) is not a normal game
    # and thus won't be counted in workload calculation
    avg = workload_to_date(df, [col])[f"{col}_season_avg"]
    minutes = pd.to_numeric(df[col], errors="coerce")
    return df["PLAYED"] & (minutes < normal_game_bar * avg)


def workload_to_date_clear_abnormal(df, stat_cols, normal_game_bar=0.3):
    # same as workload_to_date, but abnormal games are excluded from the average
    abnormal = mark_abnormal_game(df, normal_game_bar)
    return workload_to_date(df.assign(PLAYED=df["PLAYED"] & ~abnormal), stat_cols)


def recent_workload_clear_abnormal(df, stat_cols, days=7, normal_game_bar=0.3):
    # same as recent_workload, but abnormal games are excluded from the average
    abnormal = mark_abnormal_game(df, normal_game_bar)
    return recent_workload(df.assign(PLAYED=df["PLAYED"] & ~abnormal), stat_cols, days)

def add_workload(df, stat_cols, days=7, normal_game_bar=0.3):
    return pd.concat([df, workload_to_date_clear_abnormal(df, stat_cols, normal_game_bar), recent_workload_clear_abnormal(df, stat_cols, days, normal_game_bar)], axis=1)
