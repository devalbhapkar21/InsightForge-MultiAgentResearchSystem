# ⚒️ InsightForge: Multi-Agent Research System

InsightForge turns a single topic into a cited, reviewed research report. Four specialised AI steps work in sequence: one searches the web, one reads the most relevant page, one writes the report, and one critiques it.

Built with [LangChain](https://www.langchain.com/), [OpenAI](https://platform.openai.com/), [Tavily](https://tavily.com/) and [Streamlit](https://streamlit.io/).

## Features

- **One input, full report:** enter a topic and get a structured Markdown report with numbered citations.
- **Grounded writing:** the writer is instructed to use only the collected research, flag gaps, and label its own analysis.
- **Built-in review:** a critic scores each report out of 10 and lists strengths and areas to improve.
- **Visible working:** the search results and scraped content are shown alongside the report.
- **Two interfaces:** a Streamlit web app with live progress and report download, or the command line.
- **Optional extras:** password protection for the web app and LangSmith tracing.

## Architecture

```mermaid
flowchart TD
    User([User]) -->|topic| UI["Streamlit app (app.py)<br/>or command line"]
    UI --> Pipeline["Pipeline (pipeline.py)"]
    Pipeline --> Search

    subgraph Agents["Agents and chains (agents.py)"]
        Search["🔍 Search agent"] -->|search results| Reader["🌐 Reader agent"]
        Reader -->|page content| Writer["✍️ Writer chain"]
        Search -->|search results| Writer
        Writer -->|report| Critic["🧐 Critic chain"]
    end

    Search <-->|web_search| Tavily[(Tavily API)]
    Reader <-->|scrape_web| Web[(Web page)]
    Critic -->|report, feedback and sources| Results([Results])
```

| Step | Type | Input | Output |
| --- | --- | --- | --- |
| **Search** | Agent with the `web_search` tool | Topic | Summary of recent, relevant sources |
| **Reader** | Agent with the `scrape_web` tool | Topic and search results | Content from the most relevant page |
| **Writer** | Prompt chain | Topic, search results and page content | Markdown report with citations |
| **Critic** | Prompt chain | Report | Score, strengths, improvements and verdict |

Search and Reader are agents because they need to decide how to call a tool. Writer and Critic only transform text, so they are simple `prompt → model → text` chains.

The pipeline runs the steps in a fixed order and stores each output in a dictionary with the keys `search_results`, `scraped_content`, `report` and `feedback`.

### Project structure

```text
├── app.py            # Streamlit web interface
├── pipeline.py       # Runs the four steps in order; command-line entry point
├── agents.py         # Model, agents, and writer/critic prompts
├── tools.py          # web_search (Tavily) and scrape_web (BeautifulSoup)
└── requirements.txt  # Python dependencies
```

## Getting started

### Prerequisites

- Python 3.10 or later
- An [OpenAI API key](https://platform.openai.com/api-keys)
- A [Tavily API key](https://app.tavily.com/)

### 1. Clone the repository

```bash
git clone https://github.com/devalbhapkar21/InsightForge-MultiAgentResearchSystem.git
cd InsightForge-MultiAgentResearchSystem
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API keys

Create a `.env` file in the project root. It is already ignored by Git.

```env
OPENAI_API_KEY=your_openai_key
TAVILY_API_KEY=your_tavily_key

# Optional: require a password in the web app
APP_PASSWORD=choose_a_password

# Optional: trace runs in LangSmith
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_PROJECT=insightforge
```

Leave out any optional settings you don't need.

## Usage

### Web app

```bash
streamlit run app.py
```

Open the URL shown in the terminal (by default <http://localhost:8501>), enter a topic and select **Run research**. When the run finishes, the results appear in four tabs:

- **Report:** the finished report, with a button to download it as Markdown
- **Critic feedback:** the score and review
- **Search results:** what the search agent found
- **Scraped content:** what the reader agent extracted

### Command line

```bash
python pipeline.py
```

Enter a topic when prompted. Each step's output is printed to the terminal.

### From Python

```python
from pipeline import run_research_pipeline

result = run_research_pipeline("Solid-state batteries")
print(result["report"])
print(result["feedback"])
```

Pass a function as `on_step` to receive a progress message at the start of each step.

## Customisation

| To change | Edit |
| --- | --- |
| The model | `llm` in `agents.py` |
| The report structure or tone | `writer_prompt` in `agents.py` |
| The review criteria | `critic_prompt` in `agents.py` |
| The number of search results (default 5) | `max_results` in `tools.py` |
| The amount of page text read (default 3,000 characters) | `scrape_web` in `tools.py` |

To use another LLM provider, uncomment its package in `requirements.txt`, install it, replace `ChatOpenAI` in `agents.py`, and add that provider's API key to `.env`.

## Limitations

- The reader is asked to scrape only one page, so most sources are represented by short search snippets.
- Pages that need JavaScript or a login, or that block scrapers, may return little or no content.
- The critic's feedback is shown to you but is not used to revise the report automatically.
- Reports are AI-generated. Check important claims against the cited sources.

## Live here:

https://insightforge-multiagentresearchsystem.streamlit.app/
