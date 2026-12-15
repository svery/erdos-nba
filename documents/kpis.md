# KPIs and Metrics

We want to predict a few different items, and we will evaluate each with a different metric.

- Injury risk: The probability that the player suffers an injury in the near future.

    Since injuries are rare, we count "near future" as the next 7 games, rather than the next immediate game. 
    
    A false positive may cause the coach to rest a healthy player, overextending other players and putting _them_ at increased risk for injury. On the other hand, a false negative may cause a player to be overworked and suffer avoidable injury. Overall, the costs of a false negative is far greater, so we want to prioritize predicting injuries correctly, rather than correctly predicting a lack of injury. Thus we will primarily use PR-AUC to evaluate our models, supplemented by Brier score. 

- Injury location: The most likely location that the player next suffers an injury in. Should the location concern a limb, the location is split into left and right sides.

    Injuries propagate through the kinetic chain. For example, an increased risk in foot injury can also imply an increased risk in leg injury. As such, we want to predict a list of (up to three) most likely potential injury locations. The types of injuries are not particularly imbalanced, so we will use multiclass log loss to evaluate this prediction, supplemented by multiclass Brier score, as well as an accuracy score of the top three candidates.

- Injury severity: We want to predict the severity of the injury, measured in the number of games the player is expected to miss.

    We classify severity as nominal (<=2 games missed), mild (3-5 games missed), moderate (6-10 games missed), severe (>10 games missed), season-ending, and career-ending, and treat them as ordered classes. As with injuries, we want to prioritize predicting severe injuries correctly. We will evaluate the models using RPS, supplemented with recall for the last two classes (subject to a precision restraint) and asymmetric MAE (with underpredicting costing twice as much as overpredicting).