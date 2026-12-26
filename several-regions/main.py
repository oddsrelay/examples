"""Odds from several regions in one table: the UK & Ireland's raw board and one board for a list of
international regions, joined on the event id, with the highest price per outcome and where it came from.

Run: ODDSRELAY_KEY=<your key> python3 main.py --regions us,global --sports soccer
"""
from __future__ import annotations

import argparse
import sys

from api import afford, get


def board(region: str, sports: str, markets: str, limit: int, max_tokens: int | None) -> list[dict]:
    """One raw board for one code or a comma list of international codes, quoted before it is fetched."""
    params = {"region": region, "sports": sports, "markets": markets, "limit": limit}
    if not afford(get("/v2/odds/raw", {**params, "quote": "true"})[2], max_tokens):
        sys.exit(f"not fetched: region={region}; narrow --sports or pass --max-tokens")
    return get("/v2/odds/raw", params)[2]["data"]


def selection(event: dict, market: str, outcome: dict) -> str | None:
    """Name one bet: the team or player it is about, its side, its line and what the line counts. Sides and teams are
    read against this reply's own event. None when it has no side, or is about one team and does not say which."""
    side, team = outcome.get("side"), outcome.get("team")
    if side is None or (market.endswith(("_home", "_away")) and team is None):
        return None
    teams = {"home": event.get("home_team"), "away": event.get("away_team")}
    parts = (teams.get(team), outcome.get("description"), teams.get(side, side), outcome.get("point"),
             outcome.get("unit"))
    return " ".join([market, *(str(part) for part in parts if part is not None)])


def merge(boards: dict[str, list[dict]]) -> dict[str, dict]:
    """Per event id: the event as first seen, and the highest price per selection across the boards."""
    events: dict[str, dict] = {}
    for region, data in boards.items():
        for event in data:
            best = events.setdefault(event["id"], {"event": event, "best": {}})["best"]
            for book in event["bookmakers"]:
                for market in book["markets"]:
                    for outcome in market["outcomes"]:
                        key = selection(event, market["key"], outcome)
                        price = outcome.get("price") or outcome.get("back_price")
                        if key and price and price > best.get(key, (0,))[0]:
                            best[key] = (price, book["key"], book.get("region") or region)
    return events


def main() -> None:
    ap = argparse.ArgumentParser(description="Join the UK & Ireland's raw board with other regions' on the event id.")
    ap.add_argument("--regions", default="us,global", help="international region codes, comma-separated")
    ap.add_argument("--sports", default="soccer", help="comma-separated sport keys")
    ap.add_argument("--markets", default="h2h", help="comma-separated market keys")
    ap.add_argument("--limit", type=int, default=20, help="events per board")
    ap.add_argument("--max-tokens", type=int, help="spend up to this many tokens a call without asking")
    args = ap.parse_args()
    if "uk" in args.regions.split(","):
        ap.error("--regions takes international codes only: the UK & Ireland is always asked alone")
    boards = {code: board(code, args.sports, args.markets, args.limit, args.max_tokens)
              for code in ("uk", args.regions)}
    for row in sorted(merge(boards).values(), key=lambda r: r["event"]["commence_time"]):
        event = row["event"]
        print(f"{event['commence_time']}  {event.get('home_team')} v {event.get('away_team')}  ({event['id']})")
        for key, (price, book, region) in sorted(row["best"].items()):
            print(f"    {key:<44} {price:>7}  {book} ({region})")


if __name__ == "__main__":
    main()
