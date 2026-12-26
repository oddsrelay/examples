# several-regions

The UK & Ireland's raw board and one board for a list of international regions, joined on the event id: for each
event, the highest price for each outcome with the bookmaker and the region it came from. An outcome is named by its
`side` (read against each reply's own teams), the team or player it is about, its line and what the line counts, so the
join does not depend on how each bookmaker spells a team, and two different bets never share a line. An outcome with no
`side`, such as a correct score, is left out.

## Run

```sh
export ODDSRELAY_KEY="your API key"
python3 main.py
python3 main.py --regions us,ca --sports basketball --limit 10 --max-tokens 50
```

| Option | What it does |
|---|---|
| `--regions` | International region codes, comma-separated; `us,global` when left out. `uk` is always asked in its own call |
| `--sports` | Comma-separated sport keys; `soccer` when left out |
| `--markets` | Comma-separated market keys, such as `h2h,over_under,handicap`; `h2h` when left out. Horse racing has `outright_winner`, not `h2h` |
| `--limit` | Events per board; 20 by default |
| `--max-tokens` | Spend up to this many tokens a call without asking |

## Test

```sh
python3 -m unittest -v
```

The test runs `main()` on the contract's raw example with `get()` faked and no network.
