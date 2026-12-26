import copy
import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import main

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = next(p for p in (os.path.join(HERE, "..", "fixtures"), os.path.join(HERE, "fixtures")) if os.path.isdir(p))
PAGE = json.load(open(os.path.join(FIXTURES, "v2-odds-raw.page.json")))
QUOTE = json.load(open(os.path.join(FIXTURES, "v2-odds-type.quote.json")))


def boards():
    """The contract's raw page as the uk board, with sides added to its h2h outcomes, and the same event on an
    international board with its teams the other way round and one bookmaker from `us` at a higher home price."""
    uk = copy.deepcopy(PAGE)
    event = uk["data"][0]
    for book in event["bookmakers"]:
        for market in book["markets"]:
            if market["key"] == "h2h":
                market["outcomes"][0]["side"], market["outcomes"][1]["side"] = "home", "away"
    intl = copy.deepcopy(uk)
    other = intl["data"][0]
    other["home_team"], other["away_team"] = event["away_team"], event["home_team"]
    book = copy.deepcopy(other["bookmakers"][0])
    book.update(key="draftkings", title="DraftKings", region="us")
    book["markets"] = [{"key": "h2h", "outcomes": [
        {"name": other["home_team"], "price": 1.9, "side": "home"},
        {"name": other["away_team"], "price": 2.2, "side": "away"}]}]
    other["bookmakers"] = [book]
    return uk, intl, event


def run(*flags, quote=QUOTE):
    uk, intl, _ = boards()
    sent, out = [], io.StringIO()

    def fake_get(path, params, headers=None):
        sent.append((path, dict(params)))
        if params.get("quote"):
            return 200, {}, quote
        return 200, {}, uk if params["region"] == "uk" else intl
    with mock.patch.object(main, "get", fake_get), mock.patch("sys.argv", ["main.py", *flags]), \
            mock.patch("sys.stdin", io.StringIO()), redirect_stdout(out), redirect_stderr(io.StringIO()):
        main.main()
    return out.getvalue().splitlines(), sent


class SeveralRegionsTest(unittest.TestCase):
    def test_joins_on_the_id_reading_each_side_against_its_own_reply(self):
        lines, sent = run("--max-tokens", "1000")
        _, _, event = boards()
        self.assertEqual([p["region"] for _, p in sent], ["uk", "uk", "us,global", "us,global"])
        self.assertEqual({p["markets"] for _, p in sent}, {"h2h"})  # a call that names none pays for every market
        self.assertEqual(sum(event["id"] in line for line in lines), 1)
        # the us book's "away" is the uk reply's home team, and its 2.2 beats the uk books' 1.7
        self.assertTrue(any(f"h2h {event['home_team']}" in line and "2.2" in line and "draftkings (us)" in line
                            for line in lines))
        self.assertTrue(any(f"h2h {event['away_team']}" in line and "2.0" in line and "(uk)" in line
                            for line in lines))
        self.assertFalse(any("correct_score" in line for line in lines))

    def test_two_bets_never_share_a_name(self):
        event = {"home_team": "Bears", "away_team": "Lions"}
        over = {"name": "Over 5.5", "side": "over", "point": 5.5}
        names = [main.selection(event, market, {**over, **more}) for market, more in (
            ("over_under", {"unit": "points"}), ("over_under", {"unit": "touchdowns"}),
            ("team_total_home", {"unit": "points", "team": "home"}),
            ("team_total_home", {"unit": "points", "team": "away"}),  # from a bookmaker listing the match the other way
            ("player_receptions", {"unit": "receptions", "description": "Sam Hill"}),
            ("player_receptions", {"unit": "receptions", "description": "Joe Webb"}))]
        self.assertEqual(len(set(names)), 6, names)
        self.assertEqual(names[3], "team_total_home Lions over 5.5 points")
        self.assertEqual(names[4], "player_receptions Sam Hill over 5.5 receptions")
        # a team's own market with no `team`: the feed could not tell whose it is, so nor can we
        self.assertIsNone(main.selection(event, "team_total_home", over))

    def test_refuses_uk_in_the_list_before_any_call(self):
        with self.assertRaises(SystemExit):
            with redirect_stderr(io.StringIO()):
                run("--regions", "us,uk")

    def test_refuses_over_the_ceiling_before_any_data_call(self):
        with self.assertRaises(SystemExit):
            run("--max-tokens", "5", quote={"cost": 40, "remaining": 1000})


if __name__ == "__main__":
    unittest.main()
