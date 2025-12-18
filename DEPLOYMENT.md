# 🚀 Deployment Instructions

## ✅ System Status

All services are now running successfully:

- **Redis**: Running on port 6379 (healthy)
- **Backend (FastAPI)**: Running on port 8000
- **Frontend (Streamlit)**: Running on port 8501

## 🔑 Required Setup

### 1. Set Your OpenAI API Key

You need to add your OpenAI API key to use the application:

```bash
# Create .env file from template
cp .env.example .env

# Edit the .env file and replace the placeholder with your actual API key
# OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Restart Services (if needed)

After adding your API key:

```bash
docker-compose down
docker-compose up -d
```

## 🌐 Access the Application

Once your API key is set:

- **Frontend UI**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📝 Quick Test

You can test the system with these sample queries in the Streamlit UI:

1. **Medication Information**:
   - "Tell me about Ibuprofen"
   - "What are the side effects of Metformin?"

2. **Inventory Check**:
   - "Is Lisinopril in stock?"
   - "Check availability of Amoxicillin"

3. **Prescription Verification**:
   - "I want to verify my prescription for Lisinopril. My name is Michael Mizrachi."
   - "Check prescription for Daniel Katz for Metformin"

## 🗂️ Pre-Seeded Database

The system includes:

### Users (10 total):
- David Cohen
- Sarah Levi
- Michael Mizrachi
- Rachel Avraham
- Daniel Katz
- Yael Ben-David
- Jonathan Shapiro
- Noa Goldman
- Eli Friedman
- Maya Rosenberg

### Medications (5 total):
1. **Amoxicillin** (Rx) - Antibiotic - $45.00 - Stock: 150
2. **Ibuprofen** (OTC) - Pain reliever - $12.00 - Stock: 300
3. **Lisinopril** (Rx) - Blood pressure - $38.00 - Stock: 200
4. **Metformin** (Rx) - Diabetes - $25.00 - Stock: 180
5. **Atorvastatin** (Rx) - Cholesterol - $52.00 - Stock: 220

### Active Prescriptions:
- David Cohen → Amoxicillin
- Michael Mizrachi → Lisinopril
- Daniel Katz → Metformin
- Jonathan Shapiro → Atorvastatin

## 🛠️ Managing the Application

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f redis
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Rebuild After Code Changes
```bash
docker-compose up --build
```

### Clean Everything (including volumes)
```bash
docker-compose down -v
```

## 🔧 Troubleshooting

### Backend Won't Start
1. Check if OpenAI API key is set in `.env`
2. Check Redis is running: `docker ps | grep redis`
3. View logs: `docker-compose logs backend`

### Frontend Connection Issues
1. Ensure backend is running: `curl http://localhost:8000/health`
2. Check frontend logs: `docker-compose logs frontend`

### Database Issues
1. Stop and remove volumes: `docker-compose down -v`
2. Rebuild: `docker-compose up --build`

## 🌍 Language Support

The agent supports both:
- **English** (default)
- **עברית (Hebrew)**

Switch language in the Streamlit sidebar.

## ⚠️ Safety Features

The agent is programmed to:
- ✅ Provide factual medication information only
- ❌ Never give medical advice or diagnoses
- ❌ Never recommend specific medications
- 🔄 Always redirect medical questions to professionals
- 🚫 Not encourage purchases

## 📊 API Examples

### Streaming Chat (SSE)
```bash
curl -N -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about Ibuprofen"}'
```

### Simple Chat (JSON)
```bash
curl -X POST http://localhost:8000/chat/simple \
  -H "Content-Type: application/json" \
  -d '{"message": "Is Metformin in stock?"}' | jq .
```

### Health Check
```bash
curl http://localhost:8000/health | jq .
```

## 🎯 Architecture Highlights

- **Stateful Conversations**: Redis-based persistence via LangGraph checkpointer
- **Token Streaming**: Real-time response streaming with Server-Sent Events
- **Multi-Tool Agent**: 3 specialized tools for pharmacy operations
- **Safety First**: Built-in guardrails prevent medical advice
- **Production Ready**: Dockerized, health checks, error handling

---

**Note**: This system requires a valid OpenAI API key to function. Get yours at https://platform.openai.com/api-keys
