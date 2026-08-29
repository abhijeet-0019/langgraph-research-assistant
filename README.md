# 🤖 Multi-Agent Research Assistant with LangGraph

[![LangGraph](https://img.shields.io/badge/LangGraph-v0.2+-blue.svg)](https://github.com/langchain-ai/langgraph)
[![Python](https://img.shields.io/badge/Python-3.11%2B-green.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An autonomous, multi-agent research and report generation system built with **LangGraph**, inspired by the [STORM](https://arxiv.org/abs/2402.14207) research paper and the **LangChain Academy** curriculum.

The system dynamically creates a team of diverse AI analyst personas, supports **Human-in-the-Loop** steering, dispatches parallel multi-turn interviews with real-time web retrieval (Tavily & Wikipedia), and synthesizes all findings into a structured, citation-backed Markdown report.

---

## 🌟 Key Features & LangGraph Patterns

- **Multi-Perspective Planning**: Automatically extracts distinct sub-themes for any research topic and generates specialized analyst personas with defined roles, affiliations, and motives.
- **Human-in-the-Loop (HITL)**: Pauses execution before research begins to allow humans to review, approve, or provide editorial steering on analyst personas.
- **Hierarchical Subgraphs**: Each analyst conducts a multi-turn interview in an isolated `InterviewState` subgraph.
- **Parallel Dispatch & Map-Reduce (`Send` API)**: Dynamically fans out multiple interview subgraphs simultaneously, querying web sources in parallel.
- **Multi-Source Retrieval**: Combines live web search via [Tavily Search API](https://tavily.com/) and encyclopedia lookup via [Wikipedia](https://pypi.org/project/wikipedia/).
- **Structured Synthesis & Citation Preservation**: Parallel nodes compose the introduction, consolidated body insights, and conclusion while preserving exact source citations.

---

## 🏗️ Architecture & Workflow

```mermaid
flowchart TD
    START([Start: Topic & Configuration]) --> CA[create_analysts<br/>Generate AI Personas]
    CA --> HF{human_feedback<br/>Human-in-the-Loop}
    
    HF -- "Edit / Feedback" --> CA
    HF -- "Approved" --> SEND[Send API: Parallel Dispatch]
    
    subgraph InterviewSubgraph ["Interview Subgraph (Executed in Parallel per Analyst)"]
        direction TB
        AQ[ask_question<br/>Analyst Persona] --> SW[search_web<br/>Tavily Search]
        AQ --> SK[search_wikipedia<br/>Wikipedia API]
        SW --> ANS[answer_question<br/>Expert with Context]
        SK --> ANS
        ANS --> ROUTE{Turn Check}
        ROUTE -- "Next Question" --> AQ
        ROUTE -- "Complete" --> SI[save_interview<br/>Format Transcript]
        SI --> WS[write_section<br/>Generate Sub-Report]
    end
    
    SEND --> InterviewSubgraph
    
    InterviewSubgraph --> WR[write_report<br/>Synthesize Body Insights]
    InterviewSubgraph --> WI[write_introduction<br/>Compose Intro]
    InterviewSubgraph --> WC[write_conclusion<br/>Compose Conclusion]
    
    WR --> FR[finalize_report<br/>Assemble Final Report with Sources]
    WI --> FR
    WC --> FR
    
    FR --> END_NODE([End: Markdown Research Report])
```

---

## 📁 Project Structure

```
langgraph-research-assistant/
├── .env.example                # Template with required API keys
├── .gitignore                  # Ignore rules for python, jupyter, env, studio
├── LICENSE                     # MIT License
├── README.md                   # Project documentation
├── pyproject.toml              # Python project metadata
├── requirements.txt            # Project dependencies
├── langgraph.json              # LangGraph Studio configuration
├── run_cli.py                  # Terminal CLI runner with interactive HITL
├── src/
│   ├── __init__.py
│   └── research_assistant.py   # LangGraph state graphs and node implementations
└── notebooks/
    └── research_assistant.ipynb # Interactive step-by-step tutorial notebook
```

---

## 🚀 Getting Started

### 1. Prerequisites

- **Python**: 3.11 or higher
- **Git**

### 2. Clone Repository & Setup Virtual Environment

```bash
# Clone the repository
git clone https://github.com/<your-username>/langgraph-research-assistant.git
cd langgraph-research-assistant

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Windows (CMD):
.\.venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy the `.env.example` template to `.env`:

```bash
# macOS/Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Open `.env` and fill in your keys:

| Environment Variable | Description | Required | Where to Obtain |
| :--- | :--- | :---: | :--- |
| `OPENAI_API_KEY` | OpenAI API Key for GPT-4o models | **Yes** | [OpenAI Platform](https://platform.openai.com/api-keys) |
| `TAVILY_API_KEY` | Tavily Search API key for real-time web search | **Yes** | [Tavily AI](https://tavily.com/) *(Free tier available)* |
| `LANGSMITH_TRACING` | Set to `"true"` for trace observability | *Optional* | [LangSmith](https://smith.langchain.com/) |
| `LANGSMITH_API_KEY` | LangSmith API Key for monitoring runs | *Optional* | [LangSmith Settings](https://smith.langchain.com/settings) |
| `LANGSMITH_PROJECT` | Name of your LangSmith project | *Optional* | e.g. `langgraph-research-assistant` |

---

## 💻 How to Run

You can run this project in three different ways:

### Option A: Via Terminal CLI (`run_cli.py`)

Run an end-to-end research workflow directly in your terminal with interactive human-in-the-loop review:

```bash
# Default topic
python run_cli.py

# Custom topic and analyst count
python run_cli.py --topic "Advances in Solid State Battery Technology" --max-analysts 3 --output battery_report.md
```

### Option B: Via LangGraph Studio

[LangGraph Studio](https://docs.langchain.com/langsmith/studio) provides a specialized visual IDE to inspect graph state transitions, edit node inputs, and debug human-in-the-loop interruptions in real-time.

```bash
langgraph dev
```

Then open the generated Studio UI URL in your browser (e.g., `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024`).

### Option C: Via Jupyter Notebook

Step through the code and explanations cell-by-cell:

```bash
jupyter notebook notebooks/research_assistant.ipynb
```

---

## 📚 Acknowledgements & Due Credits

This project is adapted and extracted from **[LangChain Academy](https://academy.langchain.com/)**'s *"Introduction to LangGraph"* course (Module 4: Research Assistant).

- **Course Creator**: [LangChain](https://www.langchain.com/)
- **Original Course Repository**: [langchain-ai/langchain-academy](https://github.com/langchain-ai/langchain-academy)
- **Conceptual Foundation**: Inspired by Stanford's [STORM: Synthesis of Topic Outlines through Retrieval and Multi-perspective Question Asking](https://arxiv.org/abs/2402.14207) paper (Yao et al., 2024).

---

## 📄 License

This repository is licensed under the [MIT License](LICENSE).
