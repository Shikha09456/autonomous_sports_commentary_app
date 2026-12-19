
from database.connection import fetch_all


def fetch_match_deliveries(match_id, innings=1):

    """
    Fetch deliveries from ipl_matches.match_data JSONB.
    match_id is the integer id from ipl_matches.
    innings is 1 or 2.
    """

    query = """
        SELECT
            id,
            file_name,
            match_data->'innings'->(%s - 1) AS innings_data
        FROM ipl_matches
        WHERE id = %s
    """

    rows = fetch_all(query, (innings, match_id))

    if not rows:
        raise ValueError(f"Match ID {match_id} not found")

    innings_data = rows[0]["innings_data"]

    if not innings_data:
        return []

    deliveries = []

    for over_data in innings_data.get("overs", []):

        over_number = over_data.get("over", 0)

        for ball_number, delivery in enumerate(
            over_data.get("deliveries", []), start=1
        ):

            runs = delivery.get("runs") or {}
            extras = delivery.get("extras") or {}
            wickets = delivery.get("wickets") or []

            deliveries.append({
                "match_id": match_id,
                "innings": innings,
                "over": over_number,
                "ball": ball_number,

                "batter": delivery.get("batter"),
                "bowler": delivery.get("bowler"),
                "non_striker": delivery.get("non_striker"),

                "runs_batter": int(runs.get("batter", 0)),
                "runs_extras": int(runs.get("extras", 0)),
                "runs_total": int(runs.get("total", 0)),

                "extras": extras,
                "wickets": wickets
            })

    return deliveries


def summarize_match(deliveries):

    total_runs = 0
    total_wickets = 0
    legal_balls = 0

    batter_scores = {}
    bowler_stats = {}

    for delivery in deliveries:

        runs = delivery.get("runs_total", 0)
        batter_runs = delivery.get("runs_batter", 0)

        total_runs += runs

        batter = delivery.get("batter")
        bowler = delivery.get("bowler")

        if batter:
            batter_scores[batter] = (
                batter_scores.get(batter, 0) + batter_runs
            )

        extras = delivery.get("extras") or {}

        if isinstance(extras, dict):

            is_legal = not (
                extras.get("wides", 0)
                or extras.get("noballs", 0)
            )

        else:
            is_legal = True

        if is_legal:
            legal_balls += 1

        wickets = delivery.get("wickets") or []
        total_wickets += len(wickets)

        if bowler:
            stats = bowler_stats.setdefault(
                bowler,
                {"runs_conceded": 0, "wickets": 0}
            )

            stats["runs_conceded"] += runs

            for wicket in wickets:
                if wicket.get("kind") != "run out":
                    stats["wickets"] += 1

    return {
        "total_deliveries": len(deliveries),
        "total_runs": total_runs,
        "total_wickets": total_wickets,
        "legal_balls": legal_balls,
        "overs": f"{legal_balls // 6}.{legal_balls % 6}",
        "batter_scores": batter_scores,
        "bowler_stats": bowler_stats
    }
