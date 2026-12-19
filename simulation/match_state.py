
class MatchState:

    def __init__(
        self,
        team_a,
        team_b,
        playing_xi_a,
        playing_xi_b,
        total_overs=20
    ):
        self.teams = {
            team_a: playing_xi_a,
            team_b: playing_xi_b
        }

        self.team_names = [team_a, team_b]
        self.total_overs = total_overs

        self.innings = 1
        self.batting_team = team_a
        self.bowling_team = team_b

        self.score = 0
        self.wickets = 0
        self.legal_balls = 0

        self.striker = playing_xi_a[0]
        self.non_striker = playing_xi_a[1]
        self.next_batter_index = 2

        self.batter_stats = {
            player: {"runs": 0, "balls": 0, "fours": 0, "sixes": 0}
            for team in self.teams.values()
            for player in team
        }

        self.bowler_stats = {}

        self.innings_results = []
        self.target = None
        self.status = "IN_PROGRESS"
        self.result = None

        self.last_event = None

    @property
    def overs(self):
        return f"{self.legal_balls // 6}.{self.legal_balls % 6}"

    @property
    def is_innings_complete(self):
        return (
            self.wickets >= 10
            or self.legal_balls >= self.total_overs * 6
            or (
                self.target is not None
                and self.score >= self.target
            )
        )

    @property
    def run_rate(self):
        if self.legal_balls == 0:
            return 0.0

        return round(self.score / (self.legal_balls / 6), 2)

    @property
    def required_runs(self):
        if self.target is None:
            return None

        return max(0, self.target - self.score)

    @property
    def required_run_rate(self):
        if self.target is None:
            return None

        remaining = self.total_overs * 6 - self.legal_balls

        if remaining <= 0:
            return 0.0 if self.required_runs == 0 else None

        return round(
            self.required_runs / (remaining / 6), 2
        )

    def get_bowler_stats(self, bowler):
        return self.bowler_stats.setdefault(
            bowler,
            {
                "runs_conceded": 0,
                "wickets": 0,
                "legal_balls": 0
            }
        )

    def apply_delivery(self, event):
        if self.status != "IN_PROGRESS":
            raise ValueError("Match is not in progress")

        if self.is_innings_complete:
            raise ValueError("Innings is already complete")

        batter_runs = int(event.get("batter_runs", 0))
        extras = event.get("extras") or {}
        wicket = event.get("wicket")

        if batter_runs < 0 or batter_runs > 6:
            raise ValueError("Invalid batter runs")

        if not isinstance(extras, dict):
            raise ValueError("Extras must be a dictionary")

        allowed_extras = {
            "wides", "noballs", "byes", "legbyes", "penalty"
        }

        if set(extras) - allowed_extras:
            raise ValueError("Unsupported extras type")

        for value in extras.values():
            if int(value) < 0:
                raise ValueError("Extras cannot be negative")

        if extras.get("wides", 0) and extras.get("noballs", 0):
            raise ValueError("Wide and no-ball cannot occur together")

        extra_runs = sum(int(v) for v in extras.values())
        total_runs = batter_runs + extra_runs

        is_wide = extras.get("wides", 0) > 0
        is_no_ball = extras.get("noballs", 0) > 0
        is_legal = not (is_wide or is_no_ball)

        if wicket:
            if wicket.get("kind") not in {
                "bowled", "caught", "caught and bowled",
                "lbw", "stumped", "hit wicket",
                "run out", "retired hurt",
                "obstructing the field", "hit the ball twice"
            }:
                raise ValueError("Invalid wicket type")

            if wicket.get("kind") == "retired hurt":
                raise ValueError(
                    "Retired hurt is not counted as a wicket"
                )

            if wicket.get("player_out") not in {
                self.striker, self.non_striker
            }:
                raise ValueError("Invalid dismissed batter")

            if self.wickets >= 10:
                raise ValueError("All wickets have fallen")

        bowler = event.get("bowler")

        if not bowler:
            raise ValueError("Bowler is required")

        # Score update
        self.score += total_runs

        # Batter statistics
        batter_stat = self.batter_stats[self.striker]

        if is_legal or is_no_ball:
            batter_stat["balls"] += 1

        batter_stat["runs"] += batter_runs

        if batter_runs == 4:
            batter_stat["fours"] += 1

        if batter_runs == 6:
            batter_stat["sixes"] += 1

        # Bowler statistics
        bowler_stat = self.get_bowler_stats(bowler)

        bowler_stat["runs_conceded"] += (
            batter_runs
            + int(extras.get("wides", 0))
            + int(extras.get("noballs", 0))
        )

        if is_legal:
            self.legal_balls += 1
            bowler_stat["legal_balls"] += 1

        # Strike rotation
        if total_runs % 2 == 1:
            self.striker, self.non_striker = (
                self.non_striker, self.striker
            )

        # Wicket update
        if wicket:
            self.wickets += 1

            if wicket["kind"] not in {
                "run out", "retired hurt",
                "obstructing the field", "hit the ball twice"
            }:
                bowler_stat["wickets"] += 1

            dismissed = wicket["player_out"]

            if dismissed == self.striker:
                self.striker = None
            else:
                self.non_striker = None

            self._replace_dismissed_batter()

        # End of over strike change
        if is_legal and self.legal_balls % 6 == 0:
            self.striker, self.non_striker = (
                self.non_striker, self.striker
            )

        self.last_event = {
            **event,
            "total_runs": total_runs,
            "over": (self.legal_balls - 1) // 6 if is_legal else self.legal_balls // 6,
            "ball": self.legal_balls % 6 or (6 if is_legal else 0),
            "score": self.score,
            "wickets": self.wickets,
            "overs": self.overs
        }

        if self.is_innings_complete:
            self._finish_innings()

        return self.get_snapshot()

    def _replace_dismissed_batter(self):
        if self.wickets >= 10:
            return

        team = self.teams[self.batting_team]

        new_batter = (
            team[self.next_batter_index]
            if self.next_batter_index < len(team)
            else None
        )

        if new_batter is None:
            return

        self.next_batter_index += 1

        if self.striker is None:
            self.striker = new_batter
        elif self.non_striker is None:
            self.non_striker = new_batter

    def _finish_innings(self):
        self.innings_results.append({
            "innings": self.innings,
            "team": self.batting_team,
            "score": self.score,
            "wickets": self.wickets,
            "overs": self.overs
        })

        if self.innings == 1:
            self.target = self.score + 1
            self.innings = 2

            self.batting_team, self.bowling_team = (
                self.bowling_team, self.batting_team
            )

            team = self.teams[self.batting_team]

            self.score = 0
            self.wickets = 0
            self.legal_balls = 0
            self.striker = team[0]
            self.non_striker = team[1]
            self.next_batter_index = 2

        else:
            self._finish_match()

    def _finish_match(self):
        first, second = self.innings_results

        if second["score"] > first["score"]:
            wickets_remaining = 10 - second["wickets"]
            self.result = (
                f"{second['team']} won by "
                f"{wickets_remaining} wickets"
            )

        elif second["score"] < first["score"]:
            margin = first["score"] - second["score"]
            self.result = f"{first['team']} won by {margin} runs"

        else:
            self.result = "Match tied"

        self.status = "COMPLETED"

    def get_snapshot(self):
        return {
            "innings": self.innings,
            "batting_team": self.batting_team,
            "bowling_team": self.bowling_team,
            "score": self.score,
            "wickets": self.wickets,
            "overs": self.overs,
            "legal_balls": self.legal_balls,
            "striker": self.striker,
            "non_striker": self.non_striker,
            "target": self.target,
            "run_rate": self.run_rate,
            "required_runs": self.required_runs,
            "required_run_rate": self.required_run_rate,
            "batter_stats": self.batter_stats,
            "bowler_stats": self.bowler_stats,
            "status": self.status,
            "result": self.result,
            "innings_results": self.innings_results,
            "last_event": self.last_event
        }
