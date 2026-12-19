# 🏏 Autonomous Sports Commentary System
### AI-Powered Cricket Commentary | Multi-Agent Architecture | Voice-Enabled Match Intelligence

<p align="center">
  <strong>Transforming cricket match data into intelligent, human-like, real-time AI commentary.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python" />
  <img src="https://img.shields.io/badge/LLM-Groq-orange" />
  <img src="https://img.shields.io/badge/Framework-LangGraph-green" />
  <img src="https://img.shields.io/badge/UI-Streamlit-red?logo=streamlit" />
  <img src="https://img.shields.io/badge/TTS-Kokoro-purple" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-blue?logo=postgresql" />
  <img src="https://img.shields.io/badge/Container-Docker-blue?logo=docker" />
  <img src="https://img.shields.io/badge/Cloud-AWS-orange?logo=amazonaws" />
</p>

---

## 📌 1. Project Overview

The **Autonomous Sports Commentary System** is an AI-powered cricket commentary platform designed to simulate the experience of watching a live cricket match with intelligent AI commentators.

Traditional cricket applications display scores, statistics, and match information. This project goes beyond traditional scoreboards by using Large Language Models (LLMs), multi-agent orchestration, and Text-to-Speech (TTS) technology to generate contextual cricket commentary.

The system processes ball-by-ball cricket data, analyzes match situations, generates natural-language commentary, and converts generated commentary into speech.

It also aims to provide an interactive match experience through an AI-powered question-answering interface.

### 🎯 Main Objectives

- Generate intelligent cricket commentary using LLMs.
- Simulate ball-by-ball cricket matches.
- Build autonomous AI commentator agents.
- Generate natural-sounding spoken commentary.
- Analyze match situations using historical cricket data.
- Provide an interactive cricket Q&A chatbot.
- Build a scalable AI application using modern AI engineering practices.

---

## 🚀 2. Key Features

### 2.1 Autonomous Cricket Commentary

- Ball-by-ball cricket commentary generation.
- Context-aware commentary based on match situations.
- AI-generated descriptions of batting, bowling, and match events.
- Autonomous commentary generation during match simulation.
- Pause-and-resume functionality between simulated deliveries and commentary events.

### 2.2 Multi-Agent AI Architecture

The system uses LangGraph to orchestrate specialized AI agents.

**Supervisor Agent**
- Coordinates the overall workflow.
- Determines which agent should handle a particular task.
- Manages the flow of information between agents.

**Play-by-Play Agent**
- Generates ball-by-ball commentary.
- Describes batting and bowling events.
- Produces engaging cricket commentary.

**Analyst Agent**
- Interprets match situations.
- Analyzes scores, wickets, overs, and player performance.
- Generates analytical insights.

**Q&A Agent**
- Designed to answer questions about match events and statistics.
- Uses available match context and cricket information.

### 2.3 AI Commentators

The platform is designed around two AI commentator personalities to create a more engaging commentary experience.

- Contextual commentary generation.
- Different commentary styles and perspectives.
- Natural-language match descriptions.
- LLM-powered commentary generation.

### 2.4 Voice-Enabled Commentary

The system integrates Kokoro Text-to-Speech to convert generated commentary into audio.

Features include:

- AI-generated spoken commentary.
- Voice selection.
- Adjustable speech speed.
- Audio generation from commentary text.

### 2.5 Cricket Match Simulation

- Ball-by-ball match simulation.
- Innings-based simulation.
- Batter and bowler information.
- Score and wicket tracking.
- Match event generation.
- Commentary generation during simulation.

The simulation also includes a fallback delivery-generation mechanism for cases where AI-generated delivery data is unavailable.

### 2.6 Interactive Streamlit Interface

The application provides an interactive interface for:

- Starting cricket match simulations.
- Entering match and player information.
- Viewing match scores.
- Generating AI commentary.
- Listening to generated commentary.
- Interacting with the match through the available AI functionality.

---

## 🏗️ 3. System Architecture

The project follows a modular, multi-agent architecture.

```text
                Cricket Match Data
                       |
                       v
              Data Processing Layer
                       |
                       v
               Match State Manager
                       |
                       v
               Supervisor Agent
                       |
          +------------+-------------+
          |            |             |
          v            v             v
      Play-by-Play  Analyst       Q&A Agent
         Agent       Agent          |
          |            |             |
          +------------+-------------+
                       |
                       v
                LLM Integration
                  (Groq API)
                       |
                       v
              Commentary Generation
                       |
                       v
                 Kokoro TTS
                       |
                       v
                Audio Output
                       |
                       v
               Streamlit Interface
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Data Layer | Cricket match data ingestion |
| Processing Layer | Match and delivery processing |
| Supervisor Agent | Agent orchestration |
| Play-by-Play Agent | Commentary generation |
| Analyst Agent | Match analysis |
| Q&A Agent | Interactive question answering |
| LLM Layer | Natural-language generation |
| TTS Layer | Speech generation |
| Streamlit | Application interface |

---

## 🧠 4. Technology Stack

### Programming Language
- Python

### Generative AI and LLM
- Groq API
- LLM-based commentary generation
- Prompt engineering
- Context-aware generation

### Agentic AI
- LangChain
- LangGraph
- Supervisor architecture
- Specialized AI agents
- Agent orchestration
- Tool calling concepts

### Speech and Audio Processing
- Kokoro TTS
- KPipeline
- SoundFile
- NumPy
- Audio generation and processing

### NLP and Retrieval
- Sentence Transformers
- Hugging Face
- FAISS
- Vector embeddings
- Semantic similarity search
- Retrieval-Augmented Generation (RAG) concepts

### Data Engineering
- JSON data processing
- Pandas
- NumPy
- Cricsheet cricket datasets

### Database
- PostgreSQL
- pgAdmin

### Frontend
- Streamlit

### Cloud and Infrastructure
- Amazon Web Services (AWS)
- Amazon S3
- AWS Glue (planned data catalog and ETL integration)
- Amazon RDS for PostgreSQL (planned cloud database integration)
- Amazon EC2
- Amazon ECR (container registry integration, subject to permissions)

### Containerization
- Docker
- Docker Compose
- Dockerfile

### Monitoring and MLOps
- Prometheus (monitoring integration under development)
- MLflow (planned experiment tracking)
- Prompt versioning (planned)
- Model evaluation and logging (future enhancement)

---

## 📊 5. Dataset and Data Engineering

### Cricket Dataset

The project uses historical cricket match data from **Cricsheet**.

Dataset characteristics:

- IPL cricket match records.
- JSON-based match information.
- Ball-by-ball delivery information.
- Batter and bowler details.
- Runs, wickets, extras, and match events.

### Dataset Statistics

| Metric | Value |
|---|---:|
| JSON Files | 1,243 |
| Deliveries | 295,732 |
| Data Format | JSON |
| Cricket Format | IPL |

### Data Processing Pipeline

1. Collect historical cricket match JSON files.
2. Store raw cricket data.
3. Parse match and delivery information.
4. Extract batting, bowling, and match-event information.
5. Prepare structured match information.
6. Use processed information for commentary and analysis.

### Planned AWS Data Pipeline

```text
Cricsheet JSON Files
        |
        v
    Amazon S3
        |
        v
    AWS Glue
        |
        v
  Data Processing
        |
        v
 PostgreSQL / RDS
        |
        v
  AI Agent Layer
        |
        v
 Commentary Generation
```

---

## 🔍 6. RAG and Semantic Retrieval

The project explores Retrieval-Augmented Generation (RAG) to provide contextual cricket information to AI agents.

### Technologies

- Sentence Transformers
- FAISS
- Hugging Face
- Vector embeddings
- Semantic search

### Workflow

1. Process historical cricket information.
2. Convert relevant information into vector embeddings.
3. Store embeddings in a FAISS index.
4. Retrieve relevant cricket information.
5. Provide retrieved context to the LLM.
6. Generate context-aware responses.

This architecture can support historical match queries, player-related information, and contextual cricket analysis.

---

## 🔊 7. Text-to-Speech Pipeline

The project uses Kokoro TTS for speech generation.

### Workflow

```text
AI Generated Commentary
          |
          v
      Kokoro TTS
          |
          v
      KPipeline
          |
          v
     Audio Generation
          |
          v
      SoundFile
          |
          v
    Audio Playback
```

### Features

- Text-to-speech conversion.
- Voice configuration.
- Speech speed adjustment.
- Audio output generation.

---

## 💻 8. Application Interface

The application is developed using Streamlit.

### Main Interface Capabilities

- Match simulation controls.
- Player and match configuration.
- Live-style score updates during simulation.
- AI commentary display.
- Commentary audio generation.
- Match interaction and Q&A functionality.

---

## 📁 9. Project Structure

The following is a representative structure; adapt folder names to match the actual repository.

```text
autonomous_sports_commentary_app/
│
├── app.py
│
├── agents/
│   ├── supervisor_agent.py
│   ├── play_by_play_agent.py
│   ├── analyst_agent.py
│   └── qa_agent.py
│
├── tts/
│   └── kokoro_tts.py
│
├── data/
│   └── raw/
│       └── ipl_json/
│
├── utils/
│
├── database/
│
├── monitoring/
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
├── .env.example
└── README.md
```

---

## ⚙️ 10. Installation and Setup

### Prerequisites

Install the following:

- Python
- Git
- VS Code
- Docker Desktop (optional)
- PostgreSQL (if using the database integration)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Shikha09456/autonomous_sports_commentary_app.git

cd autonomous_sports_commentary_app
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Some audio and deep-learning dependencies may require additional system-specific configuration.

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key

DATABASE_URL=your_postgresql_connection_string
```

Add other credentials only when their integrations are enabled.

**Important:** Never upload your `.env` file or AWS credentials to GitHub.

### Step 5: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

---

## 🐳 11. Docker Deployment

The application supports containerization using Docker.

### Build Docker Image

```bash
docker build -t sports-commentary .
```

### Run Container

```bash
docker run -p 8501:8501 sports-commentary
```

### Docker Compose

Start the application:

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker ps
```

Stop containers:

```bash
docker compose down
```

---

## ☁️ 12. AWS Deployment Architecture

The intended cloud deployment architecture uses Amazon EC2 to host the containerized application.

### AWS Services

| Service | Purpose |
|---|---|
| Amazon S3 | Cricket dataset storage |
| AWS Glue | Data processing and cataloging |
| Amazon RDS | Managed PostgreSQL database |
| Amazon EC2 | Application hosting |
| Amazon ECR | Docker image registry |

### Deployment Flow

```text
Developer
    |
    v
  GitHub
    |
    v
 Docker Build
    |
    v
 Amazon ECR
    |
    v
 Amazon EC2
    |
    v
 Streamlit Application
    |
    v
 Users
```

AWS deployment requires the appropriate IAM permissions, security-group configuration, and environment variables.

---

## 📈 13. MLOps and Monitoring Roadmap

The project is designed to evolve into a production-oriented AI system.

### Planned MLOps Capabilities

**MLflow**
- Experiment tracking.
- Model performance tracking.
- Prompt experiment comparison.
- Evaluation history.

**Prompt Management**
- Prompt versioning.
- Prompt comparison.
- Commentary quality evaluation.

**Prometheus**
- Application metrics collection.
- Performance monitoring.
- Resource monitoring.
- Monitoring of application health.

These capabilities are under development and should not be considered fully operational until configured and tested.

---

## 🧪 14. Testing and Current Development Status

The project has undergone component-level testing and simulation runs.

| Component | Development Status |
|---|---|
| Streamlit Interface | Implemented and running |
| LangGraph Initialization | Tested |
| Supervisor Agent | Tested |
| Play-by-Play Agent | Tested |
| LLM Integration | Implemented |
| Cricket Simulation | Tested with fallback mechanism |
| Kokoro TTS | Integrated |
| Audio Generation | Tested during development |
| PostgreSQL Setup | Configured locally |
| Docker | Containerization configured |
| AWS EC2 | Deployment workflow under development |
| AWS Glue Pipeline | Planned |
| Prometheus | Under development |
| MLflow | Planned |

---

## 🔮 15. Future Enhancements

- Fully autonomous multi-agent commentary.
- Improved real-time match simulation.
- Advanced cricket statistics and analytics.
- More diverse AI commentator personalities.
- Faster speech generation.
- Speech-to-text integration using faster-whisper.
- Advanced voice interaction.
- MCP-style tools for accessing cricket statistics.
- Improved RAG-based historical match retrieval.
- Complete MLflow experiment tracking.
- Prompt evaluation and version management.
- Prometheus monitoring and alerting.
- Scalable AWS cloud deployment.
- Automated CI/CD using GitHub Actions.

---

## 🎓 16. Learning Outcomes

This project provides practical experience in:

- Generative AI application development.
- Agentic AI and multi-agent systems.
- LangGraph workflow orchestration.
- LLM integration and prompt engineering.
- Retrieval-Augmented Generation.
- Vector embeddings and semantic search.
- Text-to-Speech systems.
- Cricket data engineering.
- PostgreSQL database integration.
- Streamlit application development.
- Docker containerization.
- AWS cloud architecture.
- AI application monitoring and MLOps concepts.

---

## 👩‍💻 17. Author

**Shikha Kumari**

AI/ML Engineer | Generative AI | Agentic AI | Python

GitHub: [Shikha09456](https://github.com/Shikha09456)

Project Repository: [Autonomous Sports Commentary System](https://github.com/Shikha09456/autonomous_sports_commentary_app)

---

## ⭐ Support

If you find this project interesting, consider giving the repository a star ⭐.

**Built with Python, Generative AI, Agentic AI, and a passion for cricket! 🏏**
