# 💊 Pharmacy Assistant - AI-Powered Conversational Agent

A production-ready conversational AI pharmacy agent built with **LangGraph**, **FastAPI**, and **Streamlit**. The agent provides factual information about medications, checks inventory, and verifies prescriptions while strictly adhering to safety policies.

## 🚀 Features

- **🤖 Conversational AI**: Powered by OpenAI GPT-4o with LangGraph for stateful conversations
- **💬 Real-time Streaming**: Token-by-token response streaming for better UX
- **🔧 Multi-Tool Agent**: 3 specialized tools for pharmacy operations
- **💾 Persistent Memory**: Redis-based conversation history across sessions
- **🌍 Multi-language**: Supports English and Hebrew
- **⚠️ Safety First**: Strict policies preventing medical advice and promoting professional consultation
- **🐳 Docker Ready**: Complete containerized setup with docker-compose

## 🏗️ Architecture

```
┌─────────────────┐
│   Streamlit     │  Frontend (Port 8501)
│   Frontend      │  - Token-by-token streaming
└────────┬────────┘  - Chat interface
         │
         │ HTTP/SSE
         ▼
┌─────────────────┐
│   FastAPI       │  Backend (Port 8000)
│   Backend       │  - Streaming endpoints
└────────┬────────┘  - Agent orchestration
         │
         ├──────────────┬──────────────┐
         │              │              │
         ▼              ▼              ▼
┌─────────────┐  ┌──────────┐  ┌──────────┐
│  LangGraph  │  │  Redis   │  │  DuckDB  │
│   Agent     │  │  Saver   │  │ Database │
└─────────────┘  └──────────┘  └──────────┘
```

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.11
- **Frontend**: Streamlit
- **AI Framework**: LangGraph, LangChain
- **LLM**: OpenAI GPT-4o (GPT-5 ready)
- **Database**: DuckDB (embedded SQL database)
- **Cache/Memory**: Redis (conversation persistence)
- **Containerization**: Docker, Docker Compose

## 📋 Prerequisites

- Docker and Docker Compose installed
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd pharmacist_assistant_langgraph-
```

### 2. Set Up Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4o
```

### 3. Launch the Application

```bash
docker-compose up --build
```

This will:
- Start Redis on port 6379
- Build and start the FastAPI backend on port 8000
- Build and start the Streamlit frontend on port 8501
- Initialize the database with seed data

### 4. Access the Application

Open your browser and navigate to:
- **Frontend (Streamlit)**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 💡 Usage Examples

### Example 1: Medication Information
```
User: Tell me about Ibuprofen
Agent: [Provides detailed info about Ibuprofen including description, side effects, and warnings]
```

### Example 2: Inventory Check
```
User: Is Metformin in stock?
Agent: [Checks inventory and reports availability]
```

### Example 3: Prescription Verification
```
User: I want to verify my prescription for Lisinopril. My name is Michael Mizrachi.
Agent: [Verifies prescription status and provides details]
```

## 🔧 Agent Tools

The agent has access to 3 specialized tools:

1. **`get_med_info`**: Retrieves detailed medication information
   - Description, side effects, warnings
   - Prescription requirements (Rx/OTC)
   - Educational information only

2. **`check_inventory`**: Checks medication availability
   - Stock quantity
   - Pricing
   - Prescription requirements

3. **`verify_prescription`**: Verifies user prescriptions
   - Validates active prescriptions
   - Checks expiry dates
   - Shows refills remaining

## 📊 Database Schema

### Users Table
- 10 pre-seeded users with Hebrew and English names
- Contact information (phone, email)

### Medications Table
- **Amoxicillin** (Rx) - Antibiotic
- **Ibuprofen** (OTC) - Pain reliever
- **Lisinopril** (Rx) - Blood pressure medication
- **Metformin** (Rx) - Diabetes medication
- **Atorvastatin** (Rx) - Cholesterol medication

### Prescriptions Table
- Links users to medications
- Tracks expiry dates and refills
- 3+ active prescriptions in seed data

## ⚠️ Safety Policies

The agent strictly follows these policies:

1. ✅ **Factual Information Only**: Provides accurate medication data
2. ❌ **No Medical Advice**: Never diagnoses or recommends treatments
3. ❌ **No Prescribing**: Does not suggest specific medications for symptoms
4. 🔄 **Professional Referral**: Redirects medical questions to healthcare providers
5. 🚫 **No Purchase Encouragement**: Does not promote medication usage

## 🔄 Multi-Step Workflows

The agent handles complex multi-step conversations:

1. **Medication Info Flow**
   - User asks about medication → Agent retrieves info → Provides safety warnings

2. **Inventory Check Flow**
   - User inquires about stock → Agent checks database → Reports availability and price

3. **Prescription Verification Flow**
   - User provides name and medication → Agent verifies prescription → Confirms validity

## 🌍 Language Support

The agent supports:
- **English**: Default language
- **עברית (Hebrew)**: Full Hebrew language support

Users can switch languages in the Streamlit sidebar.

## 🛠️ Development

### Project Structure

```
pharmacist_assistant_langgraph-/
├── backend/
│   ├── main.py           # FastAPI application with streaming
│   ├── agent.py          # LangGraph agent configuration
│   ├── tools.py          # Agent tools implementation
│   ├── database.py       # DuckDB setup and seed data
│   ├── requirements.txt  # Python dependencies
│   └── Dockerfile        # Backend container
├── frontend/
│   ├── app.py           # Streamlit application
│   ├── requirements.txt # Frontend dependencies
│   └── Dockerfile       # Frontend container
├── docker-compose.yml   # Multi-container orchestration
├── .env.example        # Environment template
└── README.md           # This file
```

### Running Locally (without Docker)

#### Backend

```bash
cd backend
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here
uvicorn main:app --reload
```

#### Frontend

```bash
cd frontend
pip install -r requirements.txt
export BACKEND_URL=http://localhost:8000
streamlit run app.py
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
pytest
```

## 📝 API Endpoints

### `POST /chat`
Streaming chat endpoint with Server-Sent Events (SSE)

**Request:**
```json
{
  "message": "Tell me about Ibuprofen",
  "thread_id": "optional-thread-id"
}
```

**Response:** Streaming SSE with tokens

### `POST /chat/simple`
Non-streaming chat endpoint

**Request:**
```json
{
  "message": "Is Metformin in stock?",
  "thread_id": "optional-thread-id"
}
```

**Response:**
```json
{
  "response": "Complete response text",
  "thread_id": "thread-id-used"
}
```

### `GET /health`
Health check endpoint

## 🔐 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `OPENAI_MODEL` | Model to use | `gpt-4o` |
| `REDIS_URL` | Redis connection URL | `redis://redis:6379` |
| `DATABASE_PATH` | DuckDB database path | `/app/data/pharmacy.db` |
| `BACKEND_URL` | Backend API URL | `http://backend:8000` |

## 🐛 Troubleshooting

### Issue: Backend won't start
- Check if Redis is running: `docker ps | grep redis`
- Verify OpenAI API key is set in `.env`
- Check logs: `docker-compose logs backend`

### Issue: Database not seeding
- Remove the volume: `docker-compose down -v`
- Rebuild: `docker-compose up --build`

### Issue: Streaming not working
- Ensure browser supports SSE
- Check network tab for connection issues
- Verify backend is accessible from frontend container

## 📜 License

MIT License - feel free to use this project for learning and production.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review API docs at `/docs` endpoint

---

**⚠️ Disclaimer**: This application is for demonstration purposes. Always consult licensed healthcare professionals for medical advice, diagnosis, and treatment.