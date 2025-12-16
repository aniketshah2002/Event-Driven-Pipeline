# Scalable Data Processing Pipeline (Remote Ward Assignment)

## 🚀 Overview
This project implements a **Scalable, Event-Driven Data Pipeline** designed to handle high-volume file ingestion and processing. It adheres to **Cloud-Native** principles, utilizing decoupled microservices, asynchronous messaging, and container orchestration.

**Key Architecture Features:**
* **Zero-Cost Cloud Emulation:** Fully functional AWS environment (S3 + SQS) running locally via **LocalStack**.
* **Event-Driven:** Decoupled Ingestion and Worker layers communicating via SQS.
* **High Performance:** Built with **FastAPI** (Asynchronous) and **Redis** (Caching).
* **Orchestration:** Fully containerized and deployed on **Kubernetes (Minikube)**.

## 🛠 Tech Stack
* **Language:** Python 3.11.9
* **API Framework:** FastAPI
* **Infrastructure:** AWS S3 & SQS (Simulated via LocalStack)
* **Caching:** Redis
* **Containerization:** Docker & Docker Compose
* **Orchestration:** Kubernetes (Minikube)

## 📂 Project Structure
```text
├── api/                 # FastAPI Ingestion Service
├── worker/              # Python Background Worker
├── k8s/                 # Kubernetes Manifests
├── docker-compose.yml   # Local Development Environment
└── init-aws.sh          # Infrastructure Initialization
