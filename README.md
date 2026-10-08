# PathAI — Agentic Travel Planner

**PathAI** is an AI-powered, multi-agent travel planning system that transforms natural-language travel requests into personalized, budget-aware itineraries.

Built with **LangGraph, Groq, MCP, FastAPI, and Streamlit**, PathAI uses specialized agents for flights, hotels, weather, budgeting, and itinerary generation. A supervisor agent dynamically routes requests to the appropriate specialists, while a human-in-the-loop approval stage allows users to review and refine the generated itinerary before the final response is produced.

---

## ✨ Key Features

* **Multi-agent travel planning** using LangGraph
* **Supervisor-based dynamic routing** of specialist agents
* **Travel request guardrails** for relevance and safety
* **Flight planning** with aviation data through MCP
* **Hotel and accommodation planning**
* **Weather information** through a custom Weather MCP server
* **Budget analysis** and affordability assessment
* **Personalized day-by-day itinerary generation**
* **Human-in-the-loop approval** before final itinerary generation
* **Groq-powered LLM inference**
* **MCP client integration** for external and custom tools
* **FastAPI backend** for API-based access
* **Streamlit frontend** for interactive travel planning
* **Docker support** for containerized deployment
* **PostgreSQL configuration** for production-oriented deployment

---

## 🏗️ Architecture

```text
                         ┌──────────────────────┐
                         │   Streamlit Frontend  │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    FastAPI Backend    │
                         │  /api/travel          │
                         │  /api/travel/approve  │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │     LangGraph        │
                         │   Travel Workflow    │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │  Guardrail +          │
                         │  Supervisor Agent     │
                         └──────────┬───────────┘
                                    │
                 ┌──────────────────┼──────────────────┐
                 │                  │                  │
                 ▼                  ▼                  ▼
          ┌─────────────┐    ┌─────────────┐   ┌─────────────┐
          │ Flight Agent│    │ Hotel Agent │   │Weather Agent│
          └──────┬──────┘    └──────┬──────┘   └──────┬──────┘
                 │                  │                  │
                 ▼                  ▼                  ▼
              Aviation             Hotel           Weather
                MCP                Data              MCP
                                                     │
                 ┌───────────────────────────────────┘
                 │
                 ▼
          ┌─────────────┐
          │ Budget Agent│
          └──────┬──────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Itinerary Agent  │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Human Approval   │
        └────────┬─────────┘
                 │
          ┌──────┴──────┐
          │             │
       Approved       Feedback
          │             │
          └──────┬──────┘
                 ▼
        ┌──────────────────┐
        │   Final Agent    │
        └────────┬─────────┘
                 │
                 ▼
        ┌──────────────────┐
        │ Final Travel Plan│
        └──────────────────┘
```

---

## 🤖 Agent Architecture

PathAI separates travel planning responsibilities across specialized agents.

### Guardrail Agent

Validates whether the incoming request is relevant to travel planning and blocks clearly unrelated or unsafe requests.

### Supervisor Agent

Acts as the orchestration layer.

It:

* Understands the user's travel request
* Extracts travel constraints
* Determines which specialist agents are required
* Routes execution dynamically
* Ensures the itinerary agent is included for valid travel requests

### Flight Agent

Handles flight-related planning such as:

* Airports
* Airlines
* Routes
* Flight duration
* Airfare information
* Flight planning considerations

Flight-related data can be accessed through MCP integrations.

### Hotel Agent

Handles:

* Accommodation planning
* Hotel recommendations
* Location considerations
* Lodging preferences
* Accommodation-related budget considerations

### Weather Agent

Provides destination weather information and travel considerations through a custom Weather MCP integration.

### Budget Agent

Analyzes the financial feasibility of the trip.

It considers:

* Flights and transportation
* Accommodation
* Food
* Local transportation
* Activities
* Additional expenses
* Budget risks
* Cost-saving opportunities

### Itinerary Agent

Combines the information produced by the specialist agents and creates a realistic day-by-day travel itinerary.

The itinerary considers:

* Travel dates
* Duration
* Destination
* Interests
* Transportation
* Weather
* Accommodation
* Budget constraints

### Human-in-the-Loop

Before the final response is generated, the user can review the draft itinerary.

The user can:

* Approve the itinerary
* Provide feedback
* Request modifications

This allows the system to incorporate human feedback before producing the final plan.

### Final Agent

The final agent synthesizes the specialist outputs, itinerary, and human feedback into a concise and actionable travel plan.

---

## 🔄 LangGraph Workflow

The workflow is orchestrated using **LangGraph**.

```text
START
  │
  ▼
Guardrail
  │
  ├── Blocked ──────────────► End
  │
  ▼
Supervisor
  │
  ▼
Dynamic Agent Routing
  │
  ├── Flight Agent
  ├── Hotel Agent
  ├── Weather Agent
  ├── Budget Agent
  │
  ▼
Itinerary Agent
  │
  ▼
Human Approval
  │
  ├── Feedback ───────► Revision / Processing
  │
  └── Approved
          │
          ▼
      Final Agent
          │
          ▼
         END
```

The supervisor dynamically determines which agents should execute rather than invoking every specialist for every request.

---

## 🔌 MCP Integration

PathAI uses the **Model Context Protocol (MCP)** to connect agents with external tools and data sources.

### MCP Components

```text
PathAI
  │
  └── MCP Client
        │
        ├── Weather MCP
        │
        └── External Travel MCP Services
```

The project includes a custom weather MCP implementation:

```text
custom_weather_mcp.py
```

The MCP client is responsible for connecting the travel-planning workflow with MCP tools.

This architecture keeps external tool integrations separate from the core agent logic.

---

## 🧠 LLM

PathAI currently uses **Groq** through LangChain's `ChatGroq` integration.

Example configuration:

```python
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0.2,
    max_tokens=1000,
)
```

The LLM is used for:

* Travel request classification
* Guardrail decisions
* Supervisor routing
* Constraint extraction
* Specialist reasoning
* Budget analysis
* Itinerary generation
* Final response synthesis

---

## 🛠️ Tech Stack

| Component        | Technology    |
| ---------------- | ------------- |
| LLM              | Groq          |
| Model            | Qwen          |
| Agent Framework  | LangGraph     |
| LLM Framework    | LangChain     |
| Tool Protocol    | MCP           |
| Backend          | FastAPI       |
| Frontend         | Streamlit     |
| Database         | PostgreSQL    |
| Configuration    | Python-dotenv |
| Containerization | Docker        |
| Language         | Python        |

---

## 📁 Project Structure

```text
PathAI/
│
├── src/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── budget_agent.py
│   │   ├── final_agent.py
│   │   ├── flight_agent.py
│   │   ├── hotel_agent.py
│   │   ├── human_in_the_loop.py
│   │   ├── itinerary_agent.py
│   │   ├── supervisor_agent_with_guardrails.py
│   │   └── weather_agent.py
│   │
│   ├── prompts/
│   │   ├── __init__.py
│   │   ├── budget_prompt.py
│   │   ├── final_response_agent_prompt.py
│   │   ├── flight_agent_prompt.py
│   │   ├── guardrail_prompt.py
│   │   ├── itinerary_agent_prompt.py
│   │   └── supervisor_prompt.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── approval_request.py
│   │   ├── travel_request.py
│   │   └── travel_state.py
│   │
│   ├── __init__.py
│   ├── config.py
│   ├── graph.py
│   ├── helpers.py
│   ├── routers.py
│   └── utils.py
│
├── app.py
├── main.py
├── custom_weather_mcp.py
├── mcp_client.py
│
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/sangitabera/PathAI.git
cd PathAI
```

### 2. Create a virtual environment

```bash
python -m venv myvenv
```

Activate it on Windows:

```powershell
myvenv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_postgresql_database_url
```

The application loads credentials through environment variables rather than hard-coding secrets.

**Do not commit `.env` to GitHub.**

---

## ▶️ Running the Application

### Start the FastAPI backend

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

### Start the Streamlit frontend

In a separate terminal:

```bash
streamlit run app.py
```

The Streamlit application will provide the interactive travel-planning interface.

---

## 🔗 API Endpoints

### Health Check

```http
GET /health
```

Used to verify that the backend is running.

---

### Create Travel Plan

```http
POST /api/travel
```

Example request:

```json
{
  "message": "Plan a 5-day trip to Japan from Kolkata with a moderate budget.",
  "thread_id": "travel-session-001"
}
```

The request is processed through the LangGraph travel-planning workflow.

---

### Approve Travel Plan

```http
POST /api/travel/approve
```

Used to approve the generated itinerary or provide human feedback before final response generation.

Example payload:

```json
{
  "thread_id": "travel-session-001",
  "approved": true,
  "feedback": ""
}
```

---

## 💡 Example Request

```text
Plan a 7-day trip to Japan from Kolkata for two people.

Budget: ₹2,00,000

I am interested in food, cultural experiences, and sightseeing.
I prefer comfortable hotels and want to avoid an overly packed itinerary.
```

PathAI can then:

1. Validate the request
2. Extract the travel constraints
3. Determine required specialist agents
4. Retrieve relevant travel information
5. Analyze the budget
6. Generate a draft itinerary
7. Ask for human approval
8. Incorporate feedback
9. Generate the final travel plan

---

## 🎯 Design Principles

### Specialized Agents

Each agent has a focused responsibility rather than relying on a single large prompt for the entire task.

### Dynamic Routing

The supervisor selects agents based on the user's actual requirements.

### Tool-Driven Architecture

MCP provides a standardized interface between agents and external tools.

### Human Oversight

The itinerary is reviewed before the final response is generated.

### Constraint-Aware Planning

The system preserves important user constraints such as:

* Destination
* Origin
* Duration
* Budget
* Travel style
* Preferences

### Separation of Concerns

The project separates:

* Agent logic
* Prompts
* State and API schemas
* Routing
* Configuration
* MCP integrations
* Backend API
* Frontend UI

This makes the system easier to extend and maintain.

---

## 🐳 Docker

PathAI includes Docker configuration for containerized deployment.

Build the image:

```bash
docker build -t pathai .
```

Run the container:

```bash
docker run --env-file .env -p 8000:8000 pathai
```

Environment-specific configuration should be supplied through environment variables rather than included in the image.

---

## 🔒 Security Notes

* API keys are loaded through environment variables.
* `.env` should remain excluded from version control.
* Do not expose `GROQ_API_KEY` or database credentials in source code.
* External API limitations and unavailable data should be surfaced rather than fabricated.
* Travel information should be verified with the relevant provider before booking.

---

## 🧩 Future Improvements

Potential extensions include:

* Persistent LangGraph checkpoints
* More travel MCP servers
* Real-time flight and hotel availability
* Booking integrations
* More advanced budget optimization
* Multi-destination trip planning
* User preference memory
* Streaming agent execution
* Observability and tracing
* Agent evaluation pipelines
* Automated itinerary quality evaluation
* Production authentication and authorization
* Cloud deployment with managed PostgreSQL

---

## 📌 Project Status

**PathAI is an actively developed agentic travel-planning project focused on exploring multi-agent orchestration, MCP-based tool integration, human-in-the-loop workflows, and production-oriented AI application architecture.**

---

## 👩‍💻 Author

**Sangita Bera**

GitHub: [@sangitabera](https://github.com/sangitabera)

---

## 📄 License

This project is licensed under the terms specified in the [LICENSE](LICENSE) file.
