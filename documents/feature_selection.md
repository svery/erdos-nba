# Model Features

Here we describe the features of our dataset, and discuss our selected features.

### Existing Features

Each row is a player-date record of events this player was involved in on that date, which includes:
- Attendance and game statistics of a game on that date which the player is expected to play in, and/or
- an injury report submitted on that date.

While scraping the databases for 

| Category | Features | 
| -------- | --------------------------------- |
| Player information | Name, url, team, position |
| Game statistics | Minutes played, FGA, FTA, DRB, ORB, AST, STL, BLK, PF, shots made, maximum distance of shots, average distance of shots, touches, drives, offensive fouls, charges drawn | 
| Injury report | injury information | 


### Feature Engineering

We engineer the raw features into more easily processed features and/or more informative features as described below. The only source of leakage is in injury outcome, which we circumvent by splitting per season and updating injury outcomes at the end of each season.

| Original Feature | Engineered feature(s) | Script (in ```src/features``` unless otherwise specified) | 
| ----------------  | -------------------- | ---------------------------- |
| Date | Season | `preprocess.ipynb` |
| Game statistics | Game status | `preprocess.ipynb` |
| Game statistics | Per-minute game statistics | `ratio_transformer.py` |
| Game statistics | Recent and seasonal workload | `workload_transformer.py` |
| Injury information | Injury location (or illness if not an injury), location, and severity | `preprocess.ipynb`. | 
| Injury information | Injury outcome, history (seasonal and career), last injury type | `injury_transformer.ipynb`. | 



### Retained and dropped features

When we scraped the websites for data, we were already selective about only downloading game statistics that might be relevant to injury prediction. Through EDA and feature selection, we further honed in on certain features while dropping others from our models. We dropped features that were not directly relevant to injury or were predicted well by other features, for example, position data is well correlated with foot injury, but on-court performance data paints a much better picture while encoding position data within.


We summarize our retained features below.

- player team
- seasonal and career injury history
- recent and seasonal assists
- recent distance travelled
- recent and seasonal blocks
- recent and seasonal charges drawn
- recent and seasonal offensive and defensive rebounds
- seasonal drives
- recent field goals attempted
- recent and seasonal free throw attempts
- seasonal offensive fouls
- recent and seasonal personal fouls
- seasonal shots made
- recent average speed
- recent and seasonal steals
- recent touches
- recent and seasonal games played

The selection of game statistics indicate which movements on the court are most impactful to player health.