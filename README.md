# EduNigeria Pro - Agentic Educational Platform

An advanced educational platform for Nigeria with AI-powered autonomous agents for personalized learning, content generation, and assessment.

## Architecture Overview

- **AI Tutor Agent**: Provides 1:1 personalized tutoring
- **Lesson Generation Agent**: Auto-generates lesson plans from curriculum standards
- **Critical Thinking Assessment Agent**: Evaluates student responses beyond simple right/wrong
- **Content Moderation Agent**: Monitors user-generated content
- **Predictive Analytics Agent**: Identifies at-risk students and recommends interventions

## Tech Stack

- **Backend**: Python (FastAPI) with LangGraph and CrewAI
- **Frontend**: React with TypeScript
- **Database**: PostgreSQL with TimescaleDB for analytics
- **Cache**: Redis Cluster
- **Infrastructure**: Kubernetes (EKS) with Istio service mesh
- **LLM APIs**: OpenAI GPT-4 and DeepSeek-Coder

## Prerequisites

- Python 3.9+
- Node.js 18+
- Docker and Kubernetes
- OpenAI API key
- DeepSeek API key

## Setup

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   npm install
   ```
3. Set environment variables:
   ```bash
   export OPENAI_API_KEY=your_openai_key
   export DEEPSEEK_API_KEY=your_deepseek_key
   ```
4. Start the services:
   ```bash
   docker-compose up -d
   ```

## Development

Run the development server:
```bash
python -m uvicorn api.main:app --reload
```

## Deployment

Deploy to Kubernetes:
```bash
kubectl apply -f k8s/
```