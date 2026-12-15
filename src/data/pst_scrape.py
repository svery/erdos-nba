import pandas as pd
from pathlib import Path
from datetime import date
import asyncio
import config as configdate
import pro_sports_transactions as pst
from pro_sports_transactions.handlers import UnflareRequestHandler, UnflareConfig

## NOTE: pst is only supported by Python 3.11 and 3.12

# unflared config
config = UnflareConfig(url="http://localhost:5002/scrape") 
handler = UnflareRequestHandler(config)

# PST config
output = Path("injuries.csv")
league = pst.League.NBA
transaction_types = (pst.TransactionType.Injury,pst.TransactionType.InjuredList)
# Date range: 2011-2026 seasons
start_date = configdate.START_DATE
end_date = configdate.END_DATE


async def search_transactions() -> str:
    frames = []
    starting_row = 0
    while True:
        page = await pst.Search(
            league=league,
            transaction_types=transaction_types,
            start_date=start_date,
            end_date=end_date,
            request_handler=handler,
            starting_row = starting_row,
            ).get_dataframe()
        frames.append(page)
        starting_row += 25
        if starting_row >= 25 * page.attrs["pages"]:
            break
        await asyncio.sleep(1)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    df = asyncio.run(search_transactions())
    df.to_csv(output, index=False)