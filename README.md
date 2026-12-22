# Agentic AI System – Intelligent Tool-Based Assistant

**Developed and adapted by:** SunderVivake  
**Programme:** BS Information Technology  
**Course:** System and Network Administration  
**Project Type:** Agentic ai Project Study and Adaptation

## About the Project

Agentic AI System is a Python-based intelligent assistant designed to understand user instructions and perform different tasks using available tools.

The project is based on the LangChain framework and uses Ollama to run a locally hosted language model. FastAPI provides the web interface and API functionality, while Docker helps manage the application environment.

This repository contains my study and adaptation of an existing open-source AI agent project as part of my System and Network Administration coursework.

## Main Features

- AI-powered conversational interface.
- Tool-based task execution.
- Mathematical calculations.
- Current date and time retrieval.
- Text statistics and analysis.
- Text transformation.
- Random number generation.
- Local language model support through Ollama.
- FastAPI web application.
- Docker-based application deployment.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| LangChain | AI agent framework |
| Ollama | Local language model |
| FastAPI | Web interface and API |
| Docker | Containerization |
| Docker Compose | Service management |

## System Architecture

The application follows this general workflow:

1. The user submits an instruction through the web interface.
2. FastAPI receives the request.
3. LangChain processes the instruction.
4. The language model determines which tool is appropriate.
5. The selected tool performs the requested operation.
6. The agent returns the result to the user.

## Installation and Setup

### Requirements

- Python
- Docker and Docker Compose
- Ollama
- Git

### Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/agentic-ai-system.git
cd agentic-ai-system
```

### Start the Application

Follow the Docker Compose configuration and installation instructions included in the project.

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker compose ps
```

Open the application in your browser using the local address and port configured by the project.

## Project Development

This repository is being used as a learning and adaptation project. Further work may include:

- PostgreSQL database integration.
- Cloud-based Linux server deployment.
- Network and firewall configuration.
- Improved application security.
- Testing and documentation.

These extensions will be documented as they are implemented.

## Original Project and Attribution

This project is based on the open-source work:

## Academic Purpose

Prepared as part of the BS Information Technology course **System and Network Administration**.

The objective is to understand Agentic AI architecture, tool execution, Linux application hosting, containerization, networking, and cloud infrastructure.
