# Model Evaluation Plan

## Unit of analysis

Each row is a player-date record of events this player was involved in on that date, which includes:
- Attendance and game statistics of a game on that date which the player is expected to play in, and/or
- an injury report submitted on that date.

Our prediction target is a label per player-date row containing:
- `INJURY_NEXT_7D`: A percentage risk that the player will be injured in the next 7 days,
- `INJURY_LOCATION`: a list of most likely locations of the injury, and
- `SEVERITY`: the predicted severity (as one of six classes) of the injury.

## Split strategy and leakage

For each player, their game statistics per date are highly correlated. Random splits have major issues with leakage. The natural splits are thus by date or by player.

We propose to split the data by date. Namely, we will use walk-forward nested time series cross-validation on each season from 2011 to 2022, and keep seasons 2023--2026 as the final test set. Splitting by player is helpful mainly to measure how the model behaves on previously unknown players, but the temporal split also accomplishes this, as any players who joined the NBA after 2022 would not have any records in the training set.

Aside from `GAMES_MISSED`, all features only involve data recorded or computed from that date and previous days. `GAMES_MISSED` info involves only data before the next time that the player plays a game, so none of our features leak directly into the testing set.

One source of feature leakage is the workload the player does the day of an injury: If a player is taken out mid-game from an injury, their workload will be abnormal. To prevent this, we will train models specifically to predict _future_ injuries, so we disregard the game statistics from the day of the injury. We will also partially address the problem of a player being taken out of the game with minor (unreported) injuries by engineering the features to evaluate per-minute workload as well as per-game workload.

There are a number of alternative ways to split our data. For instance, we can isolate to injury data coming from one team or one generation of players.

A team-based split has the upside of having a consistent player environment. Travel schedules, medical staffs, and roles are consistent within a team. For that reason, each player can act as a stand-in for their archetype -- scoring superstar, back-up defensive big man. This narrowed scope also carries with it a number of biases. Some of the variables we fix, travel schedules and medical staffs, are inconsistent across the league. Moreover, while players act as a stand-in for archetypes, the player filling each role typically rotates within 3-5 years. This amounts to training our model on narrow snippets of random players' careers.

Isolating to a generation of players (say, all careers played under a collective bargaining agreement or all players from five year run of draft years) allows to observe every player's full arc. There are, however, strong generation effects on injury occurrence. Namely, play style, advances in medical technology, and league culture.

A temporal splitting appears to be the most robust. For many players, the dataset comprises their entire career, so we contain players of a wide variety of ages, roles, and genetics. The primary trouble is in choosing where to end the training window. We have opted for the 2023 season, to include a "normal" season after the COVID pandemic.

Another source of leakage we considered is that the workload of all players on the same team are correlated: If one player is out due to an injury, another player needs to pick up the slack, and may risk injury this way. Since players move around teams relatively frequently, it is difficult to split at the team level and track a fixed set of teams / players.

On the other hand, splitting by season mostly avoids this problem: Any change in workload due to one player's injury will be reflected in the others' game stats immediately, so the leakage is only most evident for one game. Splitting by season also means that workload information from the training set only leaks to the test set if players have to cover for someone out for multiple seasons, a relatively rare occurrence.

## Stress tests

We will run `permutation_score` to shuffle features, both to evaluate the importance of each feature, and to detect leakage. 

Some basic observations about the rules and roles in basketball inform how we handle outlier statistics:

- Possession statistics (FGA, drives, FTA, touches, shots made, defensive rebounds) are concentrated on one or two players per team. All of these statistics have a natural right-skew, so we apply Yeo-Johnson which respects ordinal ranking but pulls in the skew.
- Steals, blocks, charges drawn, and offensive rebounds are rare events, with most players averaging close to zero a game. In order to address the zero inflation, we apply log1p.
- The remaining statistics (minutes played, average speed, offensive distance ratio) are closer to normally distributed, so we apply StandardScaler.

We will integrate these scalers in our pipeline and evaluate their performance via cross validation.
