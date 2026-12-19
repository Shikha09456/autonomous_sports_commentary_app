import metrics
import streamlit as st
import time
from datetime import datetime

from simulation.match_state import MatchState
from simulation.delivery_engine import DeliveryEngine

from agents.play_by_play import PlayByPlayAgent
from agents.analyst_agent import AnalystAgent
from agents.qa_agent import QAAgent

from tts.kokoro_tts import KokoroTTS


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Autonomous Cricket Commentary",
    page_icon="🏏",
    layout="wide"
)

st.title("🏏 Autonomous Cricket Commentary System")
st.caption(
    "AI Match Simulation | LangGraph Agents | Groq | Kokoro TTS"
)


# --------------------------------------------------
# LOAD AGENTS
# --------------------------------------------------

@st.cache_resource
def load_delivery_engine():
    return DeliveryEngine()


@st.cache_resource
def load_commentary_agent():
    return PlayByPlayAgent()


@st.cache_resource
def load_analyst():
    return AnalystAgent()


@st.cache_resource
def load_qa_agent():
    return QAAgent()


@st.cache_resource
def load_tts():
    return KokoroTTS()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "match": None,
    "playing": False,
    "match_metadata": {},
    "commentary": None,
    "last_audio_1": None,
    "last_audio_2": None,
    "chat_history": [],
    "active_bowler": None,
    "active_over": None,
    "bowler_index": 0,
    "match_events": [],
    "tts_enabled": False,
    "voice_speed": 1.0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def parse_players(text):
    return [
        player.strip()
        for player in text.splitlines()
        if player.strip()
    ]


def choose_bowler(match):
    """
    Select a bowler automatically.
    The same bowler continues for the current over.
    """

    over_number = match.legal_balls // 6

    over_key = (match.innings, over_number)

    if st.session_state.active_over == over_key:
        return st.session_state.active_bowler

    bowling_xi = match.teams[match.bowling_team]

    max_bowler_overs = max(1, match.total_overs // 5)

    eligible = []

    for player in bowling_xi:
        stats = match.bowler_stats.get(player, {})
        legal_balls = stats.get("legal_balls", 0)

        if legal_balls < max_bowler_overs * 6:
            eligible.append(player)

    if not eligible:
        eligible = bowling_xi

    previous_bowler = st.session_state.active_bowler

    if len(eligible) > 1 and previous_bowler in eligible:
        eligible.remove(previous_bowler)

    index = st.session_state.bowler_index % len(eligible)

    bowler = eligible[index]

    st.session_state.bowler_index += 1
    st.session_state.active_bowler = bowler
    st.session_state.active_over = over_key

    return bowler


def create_match(
    team_a,
    team_b,
    xi_a,
    xi_b,
    overs,
    toss_winner,
    toss_decision,
    venue,
    pitch
):
    # Arrange batting order according to toss.
    if toss_decision == "Bat":
        first_batting = toss_winner
    else:
        first_batting = (
            team_b if toss_winner == team_a else team_a
        )

    if first_batting == team_a:
        first_team, second_team = team_a, team_b
        first_xi, second_xi = xi_a, xi_b
    else:
        first_team, second_team = team_b, team_a
        first_xi, second_xi = xi_b, xi_a

    match = MatchState(
        first_team,
        second_team,
        first_xi,
        second_xi,
        total_overs=int(overs)
    )

    st.session_state.match = match
    st.session_state.playing = False

    st.session_state.match_metadata = {
        "venue": venue,
        "pitch": pitch,
        "toss_winner": toss_winner,
        "toss_decision": toss_decision,
        "started_at": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    }

    st.session_state.commentary = None
    st.session_state.last_audio_1 = None
    st.session_state.last_audio_2 = None
    st.session_state.chat_history = []
    st.session_state.active_bowler = None
    st.session_state.active_over = None
    st.session_state.bowler_index = 0
    st.session_state.match_events = []


# --------------------------------------------------
# MATCH CONFIGURATION
# --------------------------------------------------

with st.expander("⚙️ Configure New Match", expanded=True):

    with st.form("match_configuration"):

        col1, col2 = st.columns(2)

        with col1:
            team_a = st.text_input("Team A", "India")

            xi_a_text = st.text_area(
                "Team A Playing XI (one player per line)",
                """Rohit Sharma
Virat Kohli
Shubman Gill
KL Rahul
Hardik Pandya
Ravindra Jadeja
Rishabh Pant
Kuldeep Yadav
Jasprit Bumrah
Mohammed Siraj
Arshdeep Singh""",
                height=250
            )

        with col2:
            team_b = st.text_input("Team B", "Australia")

            xi_b_text = st.text_area(
                "Team B Playing XI (one player per line)",
                """David Warner
Travis Head
Steve Smith
Marnus Labuschagne
Glenn Maxwell
Mitchell Marsh
Alex Carey
Pat Cummins
Mitchell Starc
Josh Hazlewood
Adam Zampa""",
                height=250
            )

        col3, col4 = st.columns(2)

        with col3:
            total_overs = st.selectbox(
                "Match Overs",
                [2, 5, 10, 20, 50],
                index=3
            )

            venue = st.text_input(
                "Venue",
                "Narendra Modi Stadium"
            )

            pitch = st.selectbox(
                "Pitch Condition",
                ["Balanced", "Batting Friendly", "Bowling Friendly", "Spin Friendly"]
            )

        with col4:
            toss_winner = st.selectbox(
                "Toss Winner",
                [team_a, team_b]
            )

            toss_decision = st.selectbox(
                "Toss Decision",
                ["Bat", "Bowl"]
            )

        create_button = st.form_submit_button(
            "🏏 Create New Match",
            type="primary",
            use_container_width=True
        )

        if create_button:

            xi_a = parse_players(xi_a_text)
            xi_b = parse_players(xi_b_text)

            if team_a.strip() == team_b.strip():
                st.error("Team names must be different.")

            elif not team_a.strip() or not team_b.strip():
                st.error("Enter both team names.")

            elif len(xi_a) != 11 or len(xi_b) != 11:
                st.error("Each team must have exactly 11 players.")

            elif len(set(xi_a)) != 11 or len(set(xi_b)) != 11:
                st.error("Player names must be unique within each team.")

            else:
                create_match(
                    team_a.strip(),
                    team_b.strip(),
                    xi_a,
                    xi_b,
                    total_overs,
                    toss_winner,
                    toss_decision,
                    venue,
                    pitch
                )

                st.success("New match created successfully!")


# --------------------------------------------------
# MATCH CONTROLS
# --------------------------------------------------

match = st.session_state.match

if match is not None:

    st.divider()

    st.subheader("🎮 Match Controls")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "▶️ Start / Resume",
            type="primary",
            use_container_width=True,
            disabled=match.status == "COMPLETED"
        ):
            st.session_state.playing = True

    with col2:
        if st.button(
            "⏸️ Pause",
            use_container_width=True
        ):
            st.session_state.playing = False

    with col3:
        if st.button(
            "⏹️ Stop",
            use_container_width=True
        ):
            st.session_state.playing = False

    st.session_state.tts_enabled = st.checkbox(
        "Enable both commentator voices",
        value=st.session_state.tts_enabled
    )

    st.session_state.voice_speed = st.slider(
        "Voice speed",
        min_value=0.7,
        max_value=1.3,
        value=st.session_state.voice_speed,
        step=0.1
    )

    metadata = st.session_state.match_metadata

    st.caption(
        f"Venue: {metadata.get('venue')} | "
        f"Pitch: {metadata.get('pitch')} | "
        f"Toss: {metadata.get('toss_winner')} "
        f"chose to {metadata.get('toss_decision')}"
    )

    # --------------------------------------------------
    # LIVE MATCH FRAGMENT
    # --------------------------------------------------

    @st.fragment(run_every="1m")
    def live_match():

        match = st.session_state.match

        if match is None:
            return

        # Generate one delivery per automatic refresh.
        if (
            st.session_state.playing
            and match.status == "IN_PROGRESS"
        ):

            try:
                if match.is_innings_complete:
                    st.session_state.playing = False

                else:
                    engine = load_delivery_engine()
                    commentary_agent = load_commentary_agent()

                    before = match.get_snapshot()

                    bowler = choose_bowler(match)

                    outcome = engine.generate_delivery(match)

                    outcome["bowler"] = bowler

                    # Apply actual result to deterministic scorer.
                    snapshot = match.apply_delivery(outcome)

                    event = {
                        "innings": before["innings"],
                        "batting_team": before["batting_team"],
                        "bowling_team": before["bowling_team"],
                        "batter": before["striker"],
                        "non_striker": before["non_striker"],
                        "bowler": bowler,
                        "batter_runs": outcome["batter_runs"],
                        "extras": outcome["extras"],
                        "wicket": outcome["wicket"],
                        "total_runs": outcome["batter_runs"] + sum(
                            outcome["extras"].values()
                        ),
                        "score": snapshot["score"],
                        "wickets": snapshot["wickets"],
                        "overs": snapshot["overs"],
                        "reason": outcome.get("reason", ""),
                        "venue": metadata.get("venue"),
                        "pitch": metadata.get("pitch")
                    }

                    # Generate two commentator texts.
                    commentary = commentary_agent.generate_commentary(
                        event
                    )

                    metrics.track_commentary()

                    st.session_state.commentary = commentary
                    st.session_state.match_events.append(event)

                    st.session_state.last_audio_1 = None
                    st.session_state.last_audio_2 = None

                    # Generate both voices when enabled.
                    if st.session_state.tts_enabled:

                        tts = load_tts()

                        st.session_state.last_audio_1 = (
                            tts.generate_audio(
                                commentary["commentator_1"],
                                voice="af_heart",
                                speed=st.session_state.voice_speed
                            )
                        )

                        st.session_state.last_audio_2 = (
                            tts.generate_audio(
                                commentary["commentator_2"],
                                voice="am_michael",
                                speed=st.session_state.voice_speed
                            )
                        )

                    if match.status == "COMPLETED":
                        st.session_state.playing = False

            except Exception as error:
                metrics.track_error()
                st.session_state.playing = False
                st.error(f"Match simulation error: {error}")

        # ------------------------------------------
        # SCOREBOARD
        # ------------------------------------------

        snapshot = match.get_snapshot()

        st.subheader(
            f"🏏 Innings {snapshot['innings']} | "
            f"{snapshot['batting_team']} vs {snapshot['bowling_team']}"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Score",
            f"{snapshot['score']}/{snapshot['wickets']}"
        )

        c2.metric("Overs", snapshot["overs"])

        c3.metric("Run Rate", snapshot["run_rate"])

        c4.metric(
            "Target",
            snapshot["target"] if snapshot["target"] else "—"
        )

        if snapshot["target"] is not None:
            st.write(
                f"**Runs required:** {snapshot['required_runs']} | "
                f"**Required Run Rate:** {snapshot['required_run_rate']}"
            )

        st.write(
            f"**Striker:** {snapshot['striker']} | "
            f"**Non-striker:** {snapshot['non_striker']}"
        )

        st.write(f"**Status:** {snapshot['status']}")

        if snapshot["status"] == "COMPLETED":
            st.success(snapshot["result"])

        # ------------------------------------------
        # BATTER SCORECARD
        # ------------------------------------------

        st.subheader("🏏 Batting Scorecard")

        batting_xi = match.teams[snapshot["batting_team"]]

        batting_data = []

        for player in batting_xi:
            stats = snapshot["batter_stats"][player]

            batting_data.append({
                "Batter": player,
                "Runs": stats["runs"],
                "Balls": stats["balls"],
                "4s": stats["fours"],
                "6s": stats["sixes"]
            })

        st.dataframe(
            batting_data,
            use_container_width=True,
            hide_index=True
        )

        # ------------------------------------------
        # BOWLING SCORECARD
        # ------------------------------------------

        st.subheader("🎯 Bowling Scorecard")

        bowling_data = []

        for player, stats in snapshot["bowler_stats"].items():

            balls = stats["legal_balls"]

            bowling_data.append({
                "Bowler": player,
                "Overs": f"{balls // 6}.{balls % 6}",
                "Runs Conceded": stats["runs_conceded"],
                "Wickets": stats["wickets"]
            })

        if bowling_data:
            st.dataframe(
                bowling_data,
                use_container_width=True,
                hide_index=True
            )

        # ------------------------------------------
        # COMMENTARY
        # ------------------------------------------

        st.divider()
        st.subheader("🎙️ Live Commentary")

        commentary = st.session_state.commentary

        if commentary:

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**🎤 Commentator 1**")
                st.info(commentary["commentator_1"])

                if st.session_state.last_audio_1:
                    st.audio(
                        st.session_state.last_audio_1,
                        format="audio/wav"
                    )

            with col2:
                st.markdown("**🎤 Commentator 2**")
                st.info(commentary["commentator_2"])

                if st.session_state.last_audio_2:
                    st.audio(
                        st.session_state.last_audio_2,
                        format="audio/wav"
                    )

        else:
            st.info("Start the match to receive live commentary.")

        # ------------------------------------------
        # RECENT DELIVERIES
        # ------------------------------------------

        st.subheader("📋 Recent Deliveries")

        recent_events = st.session_state.match_events[-10:]

        for event in reversed(recent_events):

            wicket_text = ""

            if event["wicket"]:
                wicket_text = (
                    f" | WICKET: {event['wicket']['kind']}"
                )

            st.write(
                f"**{event['batter']}** vs **{event['bowler']}** "
                f"| Runs: {event['total_runs']}"
                f"{wicket_text}"
                f" | Score: {event['score']}/{event['wickets']}"
            )

    live_match()


    # --------------------------------------------------
    # MATCH ANALYST
    # --------------------------------------------------

    st.divider()
    st.subheader("📊 Match Analyst")

    analyst_question = st.text_input(
        "Ask for match analysis",
        placeholder="Analyze the current match performance..."
    )

    if st.button("Generate Match Analysis"):

        if analyst_question.strip():

            try:
                analyst = load_analyst()

                context = match.get_snapshot()

                with st.spinner("Analyzing match..."):

                    result = analyst.analyze(
                        context,
                        analyst_question
                    )

                st.markdown("### Analyst Report")
                st.write(result)

            except Exception as error:
                st.error(f"Analysis error: {error}")

        else:
            st.warning("Enter an analysis question.")


    # --------------------------------------------------
    # CURRENT MATCH Q&A
    # --------------------------------------------------

    st.divider()
    st.subheader("💬 Ask AI About This Match")

    st.caption(
        "Ask questions about the current match. "
        "Answers are based on the current match state."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input(
        "Example: Who is the top scorer in this match?"
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        try:
            qa_agent = load_qa_agent()

            # Fresh snapshot on every question.
            current_context = match.get_snapshot()

            current_context["venue"] = metadata.get("venue")
            current_context["pitch"] = metadata.get("pitch")
            current_context["recent_deliveries"] = (
                st.session_state.match_events[-10:]
            )

            with st.chat_message("assistant"):

                with st.spinner("Checking current match data..."):

                    answer = qa_agent.answer(
                        current_context,
                        question
                    )

                st.write(answer)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:
            st.error(f"Q&A error: {error}")


else:
    st.info("Configure a match above to start the autonomous simulation.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Autonomous Cricket Commentary System | "
    "Python | Streamlit | Groq | LangChain | Kokoro TTS"
)
