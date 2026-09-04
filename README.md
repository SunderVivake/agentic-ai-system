# Beginner LangChain AI Agent (No API Key) — FastAPI + Docker + EC2

[![LangChain](https://img.shields.io/badge/LangChain-0.3.7-1C3C3C?logo=langchain&logoColor=white)](https://python.langchain.com)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Ollama](https://img.shields.io/badge/Ollama-local%20LLM-000000?logo=ollama&logoColor=white)](https://ollama.com)
[![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![AWS EC2](https://img.shields.io/badge/AWS-EC2-FF9900?logo=amazonec2&logoColor=white)](https://aws.amazon.com/ec2/)
[![No API Key](https://img.shields.io/badge/API%20key-not%20required-brightgreen)](#)
[![Video Walkthrough](https://img.shields.io/badge/YouTube-Watch%20the%20walkthrough-FF0000?logo=youtube&logoColor=white)](https://youtu.be/PJPieYv8eVM)

> Build and deploy your own AI agent from scratch — **no OpenAI key, no cloud LLM bills**.
> A local Ollama model does the thinking, 5 plain-Python tools do the work, FastAPI serves
> it as a web chat, and Docker Compose ships the whole thing to an EC2 box in minutes.

A **complete, beginner-friendly AI agent** built with **LangChain**.
It needs **no paid API key** because the "brain" (the LLM) runs **locally with
[Ollama](https://ollama.com)**. It is served over the web with **FastAPI** and
runs entirely in **Docker containers**, so you can deploy it on an **AWS EC2**
instance in minutes.

---

## 🎥 Video walkthrough

Watch the full build-and-deploy walkthrough on YouTube:

[![Watch the walkthrough on YouTube](https://img.youtube.com/vi/PJPieYv8eVM/maxresdefault.jpg)](https://youtu.be/PJPieYv8eVM)

▶️ **https://youtu.be/PJPieYv8eVM**

---

## What is an "agent"?

An AI agent = **an LLM (the brain) + tools (the hands)**.

You ask a question → the LLM decides *which tool* to use → the tool runs →
the LLM reads the result → it answers you. This one has **5 tools**, none of
which need an API key or the internet:

| Tool               | What it does                              | Example question                     |
|--------------------|-------------------------------------------|--------------------------------------|
| `calculator`       | Safe math                                 | "What is 12 * (3 + 4)?"              |
| `current_datetime` | Current date & time                       | "What day is it today?"             |
| `text_stats`       | Counts words & characters                 | "How many words in 'hello world'?"  |
| `text_transform`   | reverse / UPPER / lower text              | "Reverse the word banana"           |
| `random_number`    | Random number in a range                  | "Give me a random number 1 to 100"  |

---

## Project structure

```
aiagent/
├── app/
│   ├── __init__.py
│   ├── tools.py        # the 5 tools (plain Python functions)
│   ├── agent.py        # builds the LangChain agent (LLM + tools)
│   ├── main.py         # FastAPI web server (endpoints)
│   └── static/
│       └── index.html  # simple browser chat page
├── requirements.txt    # Python dependencies
├── Dockerfile          # builds the app container
├── docker-compose.yml  # runs app + Ollama together
├── .dockerignore
└── README.md
```

---

## How it works (the big picture)

```
You  ──HTTP POST /chat──▶  FastAPI (agent container)
                               │
                               ▼
                         LangChain agent
                               │  "which tool should I use?"
                               ▼
                     Ollama container (local LLM)
                               │
                               ▼
                     runs a tool, returns the answer
```

Two containers, defined in `docker-compose.yml`:
1. **ollama** — downloads and runs the free local model `llama3.2:1b`.
2. **agent** — our FastAPI + LangChain app that talks to Ollama.

---

# Part A — Run it on your own computer (optional, to test first)

**Requirements:** [Docker Desktop](https://www.docker.com/products/docker-desktop/)
installed.

```bash
# 1. Go into the project folder
cd aiagent

# 2. Build and start both containers
docker compose up -d --build

# 3. Download the model INTO the ollama container (one-time, ~1.3 GB)
docker compose exec ollama ollama pull llama3.2:1b

# 4. Test it
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 25 * 4?"}'
```

You should get: `{"response":"100"}`.

**Prefer a chat window?** Just open <http://localhost:8000/> in a browser —
there's a simple built-in chat page. Or use <http://localhost:8000/docs> for the
interactive API tester (FastAPI builds this automatically).

To stop: `docker compose down`  (add `-v` to also delete the downloaded model).

---

# Part B — Deploy on an AWS EC2 instance (full step-by-step)

## Step 1 — Launch an EC2 instance

1. Log in to the [AWS Console](https://console.aws.amazon.com/) → **EC2** → **Launch instance**.
2. **Name:** `langchain-agent`
3. **AMI:** *Ubuntu Server 22.04 LTS* (free tier eligible).
4. **Instance type:** the local LLM needs memory. Pick at least **t3.small (2 GB)**;
   **t3.medium (4 GB)** is smoother. (A tiny `t2.micro` with 1 GB will be very slow
   or run out of memory.)
5. **Key pair:** create/download one (e.g. `agent-key.pem`) — you need it to log in.
6. **Storage:** increase to **20 GB** (the model + Docker images need space).
7. **Network / Security group:** add these **inbound rules**:
   | Type       | Port | Source            | Why                     |
   |------------|------|-------------------|-------------------------|
   | SSH        | 22   | My IP             | to log in               |
   | Custom TCP | 8000 | 0.0.0.0/0         | to reach the agent API  |
8. Click **Launch instance**.

## Step 2 — Connect to the instance

On your computer (Mac/Linux terminal, or Windows PowerShell):

```bash
chmod 400 agent-key.pem
ssh -i agent-key.pem ubuntu@<YOUR_EC2_PUBLIC_IP>
```

Find `<YOUR_EC2_PUBLIC_IP>` on the EC2 instance page ("Public IPv4 address").

## Step 3 — Install Docker on the instance

Run these commands **on the EC2 instance**:

```bash
# Update and install Docker
sudo apt-get update -y
sudo apt-get install -y docker.io docker-compose-v2 git

# Start Docker and let the 'ubuntu' user run it without sudo
sudo systemctl enable --now docker
sudo usermod -aG docker ubuntu

# Apply the group change (or just log out and back in)
newgrp docker
```

Verify: `docker --version` should print a version number.

## Step 4 — Get the project onto the instance

**Option A — clone from Git** (if you pushed this project to GitHub):
```bash
git clone <your-repo-url> aiagent
cd aiagent
```

**Option B — copy from your computer** (run this on YOUR machine, not EC2):
```bash
scp -i agent-key.pem -r ./aiagent ubuntu@<YOUR_EC2_PUBLIC_IP>:/home/ubuntu/
# then on EC2:  cd aiagent
```

## Step 5 — Build and start the containers

On the EC2 instance, inside the `aiagent` folder:

```bash
# Build the app image and start both containers in the background
docker compose up -d --build

# Download the model into the ollama container (one-time, ~1.3 GB, takes a few minutes)
docker compose exec ollama ollama pull llama3.2:1b
```

Check both containers are running:
```bash
docker compose ps
```

## Step 6 — Test your deployed agent

From **your own computer**, replace the IP and run:

```bash
curl -X POST http://<YOUR_EC2_PUBLIC_IP>:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Pick a random number between 1 and 6"}'
```

Or just open the **chat page** in a browser:
```
http://<YOUR_EC2_PUBLIC_IP>:8000/
```
(The interactive API tester is at `http://<YOUR_EC2_PUBLIC_IP>:8000/docs`.)

🎉 Your LangChain agent is now live on EC2, running in Docker, with no API key.

---

## Useful commands (run on EC2, inside the project folder)

```bash
docker compose logs -f agent      # watch the agent's live logs & thinking
docker compose ps                 # see running containers
docker compose restart agent      # restart just the app
docker compose down               # stop everything
docker compose up -d --build      # rebuild after you change the code
```

---

## API reference

**POST `/chat`** — ask the agent something
```json
Request:  { "message": "What is 100 divided by 4?" }
Response: { "response": "25" }
```

**GET `/`** — the simple HTML chat page (open it in a browser)

**GET `/health`** — returns `{"status": "ok"}` (for uptime checks)

**GET `/info`** — basic info and the list of tools (JSON)

**GET `/docs`** — interactive Swagger UI (built in by FastAPI)

---

## Add your own tool (super easy)

1. Open `app/tools.py`.
2. Copy an existing tool and edit it. The **docstring** tells the LLM when to use it:
   ```python
   @tool
   def greet(name: str) -> str:
       """Say hello to someone. Input the person's name."""
       return f"Hello, {name}!"
   ```
3. Add it to the list at the bottom in `get_tools()`.
4. Rebuild: `docker compose up -d --build`.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `curl` to :8000 hangs / refused | Check the EC2 **security group** allows inbound port 8000. |
| Very slow first answer | Small instance + first model load. Use t3.medium; later answers are faster. |
| `model 'llama3.2:1b' not found` | Run the `docker compose exec ollama ollama pull llama3.2:1b` step again. |
| Container keeps restarting | `docker compose logs agent` to see the error. Often not enough RAM — use a bigger instance. |
| Want an even smaller/faster model | Set `OLLAMA_MODEL=qwen2.5:0.5b` in `docker-compose.yml` and pull that model instead. |

---

## Cost note
Ollama and the model are **free**. You only pay AWS for the EC2 instance while it
runs. **Stop or terminate the instance** in the EC2 console when you're done to
avoid charges.
