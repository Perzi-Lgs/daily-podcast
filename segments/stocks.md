---
title: Markets
tools:
  - WebFetch
---
Report the market moves for the Yahoo Finance symbols in settings.tickers.

1. For each symbol, fetch `https://query1.finance.yahoo.com/v8/finance/chart/<symbol>?range=5d&interval=1d`. Take the last two daily closes from the JSON, and compute the change in percent between them. Give the date of the last close, because markets may be closed on the episode date.
2. For each symbol that moved more than 2 percent, fetch `https://news.google.com/rss/search?q=<symbol or company name>+stock+when:2d&hl=en-US&gl=US&ceid=US:en` and report the news that explains the move.

Report facts only. Never give investment advice.
