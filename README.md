# Canadian PR Eligibility Agent

An agentic RAG assistant for exploring Canadian permanent residence eligibility through conversational AI, powered by LangGraph, Weaviate, FastAPI, and Gradio.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange)

## Table of Contents

- [About the Project](#about-the-project)
- [Key Features](#key-features)
- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Environment Variables](#environment-variables)
  - [Installation](#installation)
  - [Running Locally](#running-locally)
- [Usage](#usage)
- [Example Workflows / Conversational Flows](#example-workflows--conversational-flows)
- [System Design Details](#system-design-details)
- [Folder Structure](#folder-structure)
- [Roadmap](#roadmap)
- [Limitations and Disclaimers](#limitations-and-disclaimers)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)
- [Acknowledgements](#acknowledgements)

## About the Project

Canadian permanent residence eligibility involves complex criteria across multiple programs, with information scattered across official sources. This project addresses this by providing an AI-powered agent that ingests user profile details, retrieves relevant program information, and guides users through eligibility exploration in a conversational manner.

As a personal AI engineering project, it demonstrates practical implementation of agentic RAG systems. It is not affiliated with Immigration, Refugees and Citizenship Canada (IRCC) or any government agency. This tool is for educational and informational purposes only and does not constitute legal or immigration advice. Users should consult licensed immigration consultants or lawyers for personalized guidance.

## Key Features

- **Profile-Aware Exploration**: Ingests and updates user profiles including age, education, work experience, language scores, and Canadian ties.
- **Hybrid Retrieval**: Uses Weaviate for vector and semantic search to match profiles to PR programs.
- **SentenceTransformer Embeddings**: Embeds user profiles for efficient similarity matching.
- **LangGraph Orchestration**: Manages stateful, multi-step workflows for ingestion, retrieval, reasoning, and response generation.
- **Chat-Based UI**: Interactive experience via Gradio for iterative conversations.
- **FastAPI Backend**: RESTful services for API interactions.
- **Data Ingestion**: Scrapes and processes PR program data using BeautifulSoup and Selenium.
- **Extensible Architecture**: Supports adding new tools, validators, and pipelines.

## Architecture Overview

The system follows an agentic RAG pattern where user inputs flow through a conversational interface to a backend agent that orchestrates data retrieval and reasoning.

```
User
  ↓
Gradio UI
  ↓
FastAPI Backend
  ↓
LangGraph Agent
  ├─ Profile Ingestion
  ├─ Weaviate Retrieval
  ├─ LLM Reasoning
  └─ Response Generation
```

## Tech Stack

| Layer          | Technology          | Purpose                                      |
|----------------|---------------------|----------------------------------------------|
| Backend       | FastAPI             | RESTful API services                        |
| Orchestration | LangGraph           | Stateful agent workflows                    |
| Vector DB     | Weaviate            | Hybrid search and data storage              |
| Embeddings    | SentenceTransformer | Profile and document embedding              |
| Cache/State   | Redis               | Session management and caching              |
| UI            | Gradio              | Chat-based user interface                   |
| Scraping      | BeautifulSoup, Selenium | Data extraction from web sources          |
| LLM           | LLM APIs            | Reasoning and response generation           |

## Getting Started

### Prerequisites

- Git
- Python 3.10 or higher
- Weaviate instance (local or cloud)
- Redis instance (local or cloud)
- Optional: Docker for containerized setup

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
LLM_API_KEY=your_llm_api_key_here
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=your_weaviate_api_key_here
REDIS_URL=redis://localhost:6379
APP_ENV=development
APP_PORT=8000
```

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/canadian-pr-agent.git
   cd canadian-pr-agent
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Locally

1. Start the FastAPI backend:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

2. In a separate terminal, start the Gradio UI:
   ```bash
   python app/frontend/frontend.py
   ```

Access the application at `http://localhost:7860` for the UI and `http://localhost:8000` for the API.

## Usage

Start the application as described in Getting Started. Users provide profile details through the chat interface, such as age, education, work experience, language scores, and Canadian connections. The agent processes this information, retrieves relevant PR program data, and generates conversational responses to explore eligibility pathways.

Example: A user inputs their profile, and the agent suggests Express Entry streams, explains requirements, and offers to refine based on updated details.

## Example Workflows / Conversational Flows

### Express Entry Exploration
Users share their education and work experience. The agent retrieves Express Entry program details, calculates potential points, and discusses eligibility thresholds.

- Matches profile to Federal Skilled Worker Program.
- Explains point system and trade-offs.
- Suggests language test improvements for higher scores.

### Comparing Express Entry vs Provincial Nominee Programs (PNP)
Users provide location preferences and ties to provinces. The agent compares federal and provincial options, highlighting PNP advantages for specific regions.

- Retrieves data for relevant PNPs like Ontario Immigrant Nominee Program (OINP).
- Discusses eligibility differences and application processes.
- Guides on choosing based on user priorities.

### Updating Language Scores
Users update IELTS or CELPIP scores. The agent re-evaluates profiles, adjusts point calculations, and explores new pathways.

- Re-embeds updated profile in Weaviate.
- Identifies programs where scores meet thresholds.
- Provides follow-up questions for further refinement.

## System Design Details

User profiles are embedded using SentenceTransformer for semantic representation. PR program data, scraped and structured, is stored in Weaviate with vector indexes. Hybrid search combines vector similarity with keyword matching for accurate retrieval.

LangGraph orchestrates workflows: ingesting profiles, querying Weaviate, reasoning with an LLM over retrieved data, and generating responses. The LLM integrates retrieval results to provide context-aware, conversational guidance.

This design emphasizes modularity, allowing easy extension of tools and data sources.

## Folder Structure

```
.
├── app/
│   ├── api/              # API endpoints and routes
│   ├── agents/           # LangGraph agent definitions and workflows
│   ├── core/             # Core utilities and configurations
│   ├── services/         # Business logic services (e.g., Redis client)
│   ├── models/           # Data models and schemas
│   └── utils/            # Helper functions and data processing
├── data/                 # Scraped and processed PR program data
├── docs/                 # Documentation and design docs
├── tests/                # Unit and integration tests
└── README.md
```

- `app/`: Main application code, organized by concern.
- `data/`: Stores curated program data and schemas.
- `docs/`: Project documentation.
- `tests/`: Test suites for validation.

## Roadmap

- [ ] Expand coverage to additional PR programs.
- [ ] Enhance reasoning transparency with explanations.
- [ ] Implement profile persistence and user authentication.
- [ ] Improve scraper reliability and error handling.
- [ ] Add bilingual support for French and English.
- [ ] Include better guidance on eligibility trade-offs.

## Limitations and Disclaimers

This project is for educational and informational purposes only. It does not provide legal or immigration advice and is not affiliated with IRCC or any government entity. Eligibility determinations are complex and subject to change; users must verify all information from official Canadian immigration sources. Consult licensed immigration consultants or lawyers for personalized advice.

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit changes: `git commit -m 'Add your feature'`.
4. Push to the branch: `git push origin feature/your-feature`.
5. Open a pull request.

Please ensure code follows project standards and includes tests where applicable.

## License

This project is not open source. See the [LICENSE](LICENSE) file for usage terms.

## Contact

- **Vivek Patel**
- GitHub: [vivek1999patel](https://github.com/vivek1999patel)
- LinkedIn: [Vivek Patel](https://www.linkedin.com/in/vivekpat/)
- Email: viveks11099p@gmail.com

## Acknowledgements

Thanks to the open-source communities behind FastAPI, LangGraph, Weaviate, and other tools used in this project. Inspired by best practices in AI engineering and README documentation. Always verify information from official IRCC sources.