# EduNigeria Pro - Kubernetes Deployment Configuration

This directory contains Kubernetes manifests for deploying the EduNigeria Pro platform with all its autonomous AI agents.

## Architecture Overview

### Services:
- API Gateway (FastAPI)
- AI Tutor Agent
- Lesson Generation Agent  
- Critical Thinking Assessment Agent
- Content Moderation Agent
- Predictive Analytics Agent
- Database (PostgreSQL)
- Cache (Redis)
- Message Queue (RabbitMQ)

### Infrastructure:
- AWS EKS (Lagos region)
- Istio service mesh
- KEDA for autoscaling
- Prometheus + Grafana for monitoring