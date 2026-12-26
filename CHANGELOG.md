# Changelog

## Unreleased

- Every printed command names its markets, as a call that names none pays for every market in the feed. `several-regions`
  takes `--markets`, `h2h` when left out, and `in-play-odds-in-python` reads the raw board with the event's id and
  `markets=h2h`, where it read the event route and paid for every market.
- `several-regions`: the UK & Ireland's raw board and one board for a list of international regions, joined on the
  event id, with the highest price for each bet and the bookmaker and region it came from. A bet is named by its
  `side`, the team or player it is about, its line and what the line counts, so two different bets never share a line.
- `in-play-odds-in-python`: follows one football event from before kick-off into play. Each read with
  `inPlay=include` prints the time, `in_play` and every venue's match result (`h2h`) price, and says once when the
  event goes in play, under the same event id. It takes `--region`, and a free `quote=true` price
  check against `--max-tokens` comes before the reads.
- The three n8n workflows send `region=uk` on every OddsRelay request, so an account whose home region is another
  one is not refused (`region_required`).
- Regions: the API now serves 20 more regions beside the UK & Ireland. The README says which examples read which
  regions; `odds-screen` documents a comma list of international codes on `--region`; `historical-odds-in-python`
  takes `--region`; `racing-board` and `flumine-bookmaker-prices` name `region=uk` on their calls, so an account
  whose home region is another one is not refused. The matched-board examples say they are `uk` only.
- `flumine-bookmaker-prices` no longer calls the board "pre-match": in-play prices are served, and the poll leaves
  them out.

- `n8n-back-lay-log-sheets`: an n8n workflow that logs close back and lay pairs to Google Sheets. It reads the
  Standard matched board for a sport or chosen competitions, puts each bookmaker back price beside the lowest
  exchange lay with enough money available at that price, and keeps pairs at or above a rating after
  commission. It reads the sheet first and adds a row only for a pair the sheet does not hold yet, or one whose
  back or lay price has moved by a set percentage since its last row, with the earlier prices beside it.
- `n8n-oddsmatcher-sheets` now reads the sheet before it writes: rows whose pair has left the board are
  removed, bottom up, in runs of neighbouring rows. It also takes a competition list, a lowest rating and the
  least money available at the lay price, and its sheet is named once, in Settings.
- Both Google Sheets workflows try each API call three times, then stop with the status, the API's error code
  and request id and what to do, leaving the sheet unchanged.
- `n8n-oddsmatcher-sheets` and `n8n-price-moves-telegram`: two n8n workflows on the HTTP Request node, with
  the key in a Header Auth credential and a free `quote=true` price check against a cap before each read. The
  first adds or updates one Google Sheets row per bookmaker back price beside the lowest exchange lay, rated
  with and without commission, matched on `row_key`. The second keeps the last price of each outcome in the
  workflow's static data and sends the moves at or past a threshold to Telegram in one message.
- `flumine-bookmaker-prices`: UK and Irish bookmakers' win prices beside Betfair's in a flumine strategy. A
  `BackgroundWorker` polls the next races on the raw board with `If-None-Match` and hands each new board to the
  strategy as a `CustomEvent`; races are matched to Betfair markets by start time, and prices to runners by name. It
  places no orders, and the Betfair client is set to paper trading.
- `racing-board`: a price table for the next races on the each-way, extra-place or BOG board, posted to Discord or
  Telegram, with the last `ETag` kept between runs so an unchanged board is a free `304` and no post, and a digest of
  the last post so a table that reads the same is not posted twice.
- The first four examples: `oddsmatcher-50`, `odds-screen`, `conditional-polling` and `csv-export`.
