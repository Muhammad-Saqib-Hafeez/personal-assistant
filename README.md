# Autonomous AI Portfolio Agent & Lead Pipeline 

An intelligent, context-aware AI assistant engineered to act as a 24/7 technical representative and lead-generation tool. Built with FastAPI, LangChain, and Groq, and deployed via Docker on AWS EC2.

Unlike standard chatbots that simply pass prompts to an LLM, this system utilizes an **Intent Routing Layer** to classify users (e.g., Recruiter, Client, Peer) and dynamically trigger strict business workflows—such as bypassing the LLM to execute CRM data entry and automated email confirmations.

## System Architecture

1. **API Gateway:** FastAPI handles asynchronous inbound requests from the frontend widget.
2. **Intent Engine:** LangChain + Pydantic strictly parses conversation history to classify intent and extract entities (Name, Email, Phone).
3. **Knowledge Retrieval (RAG):** Vector database integration grounds the AI in my actual resume, projects, and technical skills to prevent hallucination.
4. **CRM Pipeline:** Automated Google Sheets API integration and SMTP email notifications triggered on successful lead capture.
5. **Deployment:** Containerized via Docker and hosted on a headless AWS EC2 instance.

## Engineering & Architectural Decisions

Building an autonomous agent required solving several real-world bottlenecks:

* **Challenge: Token Burn & Latency on Simple Tasks**
  * *Context:* Sending the entire conversation history and triggering the RAG pipeline for simple tasks (like a user providing their email address) caused high latency and wasted API tokens.
  * *Solution:* Implemented an "Early Exit" routing architecture. The system analyzes the last 6 messages. If the intent is flagged as `scheduler` and contact details are present, the system short-circuits. It bypasses the Vector DB and generation LLM entirely, instantly executing the Python CRM script and returning a hardcoded success response.

* **Challenge: LLM Hallucinations on Pricing/Availability**
  * *Context:* Generic LLMs will often confidently make up project timelines or freelance rates.
  * *Solution:* Strict system prompting combined with RAG ensures the model only answers based on injected context. If asked a question outside the scope of my portfolio, the system is instructed to pivot the conversation back to booking a consultation.

* **Challenge: Secure Cloud Deployment**
  * *Context:* Deploying to the cloud while keeping API keys (Groq, Google Sheets credentials) strictly out of version control.
  * *Solution:* Built a `python:3.11-slim` Docker image to eliminate environment variables. Deployed to AWS EC2 using a `.env` file injected directly into the running container, with AWS Security Groups restricting inbound traffic strictly to SSH and the FastAPI port.

## Tech Stack

* **Backend:** Python 3.11, FastAPI, Uvicorn
* **AI/LLM Engine:** LangChain, Groq (Llama-3-70b), Pydantic (Strict JSON Parsing)
* **Data & Integrations:** Google Sheets API (`gspread`), `smtplib` (Email), Vector DB (RAG)
* **DevOps & Cloud:** Docker, AWS EC2 (Ubuntu), Linux/Bash

## Run Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/Muhammad-Saqib-Hafeez/personal-assistant.git
   cd personal-assistant
Create a .env file in the root directory:

Code snippet
GROQ_API_KEY=your_key_here
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
Add your google_key.json credentials file to the root directory.

Build and run using Docker:

Bash
docker build -t yourname-portfolio-api .
docker run -p 8000:8000 --env-file .env yourname-portfolio-api
Access the interactive API documentation at: http://localhost:8000/docs

Let's Connect
I am a Full-Stack AI Engineer actively looking for backend/AI roles and freelance opportunities.
If you want to discuss system design, RAG architectures, or cloud deployment, feel free to reach out!

LinkedIn: [www.linkedin.com/in/saqib-hafeez]
