
import time
import threading
from database.connection import fetch_all


class ReplayEngine:

    def __init__(self, match_id, innings=1, delay=3):

        self.match_id = match_id
        self.innings = innings
        self.delay = delay

        self.paused = threading.Event()
        self.paused.set()

        self.stopped = False

        self.score = 0
        self.wickets = 0
        self.legal_balls = 0

    def get_deliveries(self):

        query = """
            SELECT *
            FROM deliveries
            WHERE match_id = %s
              AND innings = %s
            ORDER BY over, ball;
        """

        return fetch_all(
            query,
            (self.match_id, self.innings)
        )

    @staticmethod
    def get_value(event, *keys, default=None):

        for key in keys:
            if event.get(key) is not None:
                return event[key]

        return default

    def is_legal_delivery(self, event):

        extras = self.get_value(
            event, "extras", default={}
        )

        if not isinstance(extras, dict):
            extras = {}

        return not (
            extras.get("wides", 0)
            or extras.get("noballs", 0)
        )

    def update_score(self, event):

        runs = int(self.get_value(
            event, "runs_total", "total_runs",
            default=0
        ))

        self.score += runs

        wicket_data = self.get_value(
            event, "wickets", "wicket", default=[]
        )

        if isinstance(wicket_data, dict):
            wicket_data = [wicket_data]

        if isinstance(wicket_data, list):
            self.wickets += len(wicket_data)

        if self.is_legal_delivery(event):
            self.legal_balls += 1

        event["current_score"] = self.score
        event["current_wickets"] = self.wickets

        event["current_overs"] = (
            f"{self.legal_balls // 6}."
            f"{self.legal_balls % 6}"
        )

        return event

    def pause(self):
        self.paused.clear()
        print("Replay paused")

    def resume(self):
        self.paused.set()
        print("Replay resumed")

    def stop(self):
        self.stopped = True
        self.paused.set()
        print("Replay stopped")

    def start(self):

        deliveries = self.get_deliveries()

        if not deliveries:
            print("No deliveries found for this match.")
            return

        print(f"Starting match replay: {self.match_id}")

        for delivery in deliveries:

            if self.stopped:
                break

            self.paused.wait()

            if self.stopped:
                break

            event = self.update_score(delivery)

            print(
                f"\nScore: {self.score}/"
                f"{self.wickets} "
                f"({event['current_overs']} overs)"
            )

            # Send this delivery to the AI agent
            yield event

            time.sleep(self.delay)

        print("\nReplay completed.")
