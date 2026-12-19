import streamlit as st

from agents.play_by_play import PlayByPlayAgent
from tts.kokoro_tts import KokoroTTS


# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="AI Cricket Commentary",
    page_icon="🏏",
    layout="wide"
)


# -----------------------------
# LOAD MODELS
# -----------------------------

@st.cache_resource
def load_agent():
    return PlayByPlayAgent()


@st.cache_resource
def load_tts():
    return KokoroTTS()


# -----------------------------
# HEADER
# -----------------------------

st.title("🏏 Autonomous AI Cricket Commentary")
st.caption(
    "Multi-Agent Commentary System | "
    "LangChain + Groq + Kokoro TTS + Streamlit"
)

st.divider()


# -----------------------------
# MATCH INPUT
# -----------------------------

st.subheader("🎮 Match Delivery")

col1, col2, col3 = st.columns(3)

with col1:
    batter = st.text_input("Batter", "Virat Kohli")
    bowler = st.text_input("Bowler", "Jasprit Bumrah")

with col2:
    non_striker = st.text_input("Non-striker", "Rohit Sharma")
    runs = st.number_input("Runs scored", 0, 7, 4)

with col3:
    over = st.number_input("Over", 0, 20, 12)
    ball = st.number_input("Ball", 1, 10, 3)

score = st.text_input("Current Score", "105/2")
speed = st.slider("Commentary voice speed", 0.7, 1.3, 1.0)

st.divider()


# -----------------------------
# GENERATE COMMENTARY
# -----------------------------

if st.button("🎙️ Generate Commentary", type="primary"):

    event = {
        "batter": batter,
        "bowler": bowler,
        "non_striker": non_striker,
        "runs": int(runs),
        "over": int(over),
        "ball": int(ball),
        "score": score,
        "wickets": 0
    }

    try:
        with st.spinner("AI commentators are generating commentary..."):

            agent = load_agent()
            result = agent.generate_commentary(event)

            st.session_state["commentary"] = result
            st.session_state.pop("audio_1", None)
            st.session_state.pop("audio_2", None)

    except Exception as e:
        st.error(f"Commentary generation failed: {e}")


# -----------------------------
# DISPLAY COMMENTARY
# -----------------------------

if "commentary" in st.session_state:

    result = st.session_state["commentary"]

    st.subheader("🎧 Live AI Commentary")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🎤 Commentator 1")
        st.info(result.get("commentator_1", ""))

    with col2:
        st.markdown("### 🎤 Commentator 2")
        st.info(result.get("commentator_2", ""))

    st.divider()

    # -------------------------
    # GENERATE VOICES
    # -------------------------

    st.subheader("🔊 Text to Speech")

    if st.button("Generate Both Commentator Voices"):

        try:
            tts = load_tts()

            with st.spinner("Generating commentator voices..."):

                audio_1 = tts.generate_audio(
                    result["commentator_1"],
                    voice="af_heart",
                    speed=speed
                )

                audio_2 = tts.generate_audio(
                    result["commentator_2"],
                    voice="am_michael",
                    speed=speed
                )

                st.session_state["audio_1"] = audio_1
                st.session_state["audio_2"] = audio_2

            st.success("Both commentator voices generated!")

        except Exception as e:
            st.error(f"TTS generation failed: {e}")

    # -------------------------
    # PLAY AUDIO
    # -------------------------

    if "audio_1" in st.session_state:

        st.markdown("#### 🎙️ Commentator 1 - Voice")

        st.audio(
            st.session_state["audio_1"],
            format="audio/wav"
        )

        st.download_button(
            "Download Commentator 1 Audio",
            data=st.session_state["audio_1"],
            file_name="commentator_1.wav",
            mime="audio/wav"
        )

    if "audio_2" in st.session_state:

        st.markdown("#### 🎙️ Commentator 2 - Voice")

        st.audio(
            st.session_state["audio_2"],
            format="audio/wav"
        )

        st.download_button(
            "Download Commentator 2 Audio",
            data=st.session_state["audio_2"],
            file_name="commentator_2.wav",
            mime="audio/wav"
        )


st.divider()

st.caption(
    "Powered by Groq LLM, LangGraph-ready Agent Architecture "
    "and Kokoro-82M Text-to-Speech"
)
