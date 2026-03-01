# PoC AI Chatbot Platform Architecture Plan

This document outlines the foundational scaffolding and high-level technical architecture for the Proof of Concept (PoC) enterprise AI-powered customer chatbot platform.

## User Review Required
> [!IMPORTANT]
> Please review the updated PoC architecture diagram aligning exactly with your requested FastAPI-centric flow. The UI gets its token from Supabase, talks to FastAPI, which then connects to the AI Orchestrator (LangGraph). The AI Orchestrator then uses the FastAPI Tools Registry (Relational Tools, Retrieval Tools, Gmail Tools).

## Proposed Foundations

### 1. High-Level Solution Architecture
An updated visual overview showing FastAPI as the central hub managing Auth, the AI Orchestrator, and the Tools Registry.

```mermaid
graph TD
    User([User]) --> UI[React UI Vercel]
    
    UI <--> |1. Gets Auth Token| SupabaseAuth[(Supabase Auth)]
    UI <--> |2. Connects via WebSocket| API[FastAPI Gateway Render]
    
    subgraph FastAPI_Backend [FastAPI Backend]
        API --> |3. Connects to| Orchestrator[AI Orchestrator LangGraph]
        
        Orchestrator --> |4. Requests Actions| Tools[FastAPI Tools Registry]
        Orchestrator -.-> |State Abstraction| Memory[In-Memory Saver]
        
        Tools --> Tool1[Relational Tools]
        Tools --> Tool2[Retrieval Tools]
        Tools --> Tool3[Gmail Tools]
    end
    
    API -.-> |Verifies Token| SupabaseAuth
    
    Tool1 --> |Queries| Data[(Supabase DB Relational pgvector)]
    Tool2 --> |Queries| Data
    Tool3 --> |Sends Email| Gmail([Gmail])
```

### 2. Architectural Guardrails
- **FastAPI-Centric Gateway:** FastAPI acts as the strict single point of entry and the primary execution boundary for Auth, Bot Orchestration, and Tool executions.
- **Fail-Safe & Graceful Degradation:** The AI natively orchestrates a handoff by generating a ticket number and sending an email via the Gmail Tool with the customer's request and background.
- **Compliance Basics:** Secure communication (HTTPS) and data masking for sensitive PII. Reliance on Supabase Auth & RLS.
- **Unified Backend Strategy:** Supabase will centralize Authentication, Relational Data (Lending DB), Vector Data (pgvector), and File Storage to accelerate the PoC.

### 3. API, Tools & Integration Architecture
The solution flow follows the strict pattern mediated by FastAPI:
1. **UI Authentication:** UI gets its Token from Supabase Auth.
2. **Gateway:** UI establishes a **WebSocket connection** with FastAPI (API routers) instead of standard HTTP. This prevents timeouts during long LLM inferences and allows for real-time streaming of tokens to the UI. The WebSocket payload initiates with the token validation.
3. **Orchestration:** The AI Orchestrator (built with LangGraph) lives inside FastAPI and manages the multi-turn agentic loop. 
   - **State Persistence Abstraction:** The LangGraph agent's conversational state/memory will be explicitly abstracted using an interface (e.g., LangGraph's base `BaseCheckpointSaver`). For the immediate MVP, it will use an `MemorySaver`, but this abstraction ensures we can swap to a Supabase Postgres checkpointer in the future with zero changes to the Orchestrator logic.
4. **Tools Registry:** When the Orchestrator needs information or needs to perform an action, it leverages the specialized FastAPI Tools Registry, which includes:
   - **Relational Tools:** Connecting to Supabase for structured lending context.
   - **Retrieval Tools:** Connecting to Supabase Vector DB for unstructured context.
   - **Gmail Tools:** Adapters for sending the handoff emails.

### 4. Code Layering Principles
- **API / Presentation Layer (FastAPI Routers):** Handles incoming REST/WebSocket connections, JWT validation, and input parsing.
- **Orchestration Layer (LangGraph):** Manages stateful agent flows, reasoning loops, and decides when to call a tool. It communicates strictly with the internal FastAPI Tool Registry.
- **Tools/Integration Layer:** The actionable endpoints and internal services managed by FastAPI that execute against Supabase or External Services (Gmail).

### 5. Folder Structure
A consolidated mono-repo structure representing all individual technical components, APIs, database schemas, and configurations.

```text
/03_agentic_chatbot (GitHub root)
  /docs                # Design documents, architecture diagrams
  
  /backend             # Deployed to Render
    /api               # FastAPI Routers (Gateway, Auth Validation, endpoints)
    /orchestrator      # AI Orchestrator (LangGraph flows, prompts)
    /tools             # Tools Registry (relational_tools.py, retrieval_tools.py, gmail_tools.py)
    /services          # Core connection clients (supabase_client.py, etc.)
  
  /frontend            # Deployed to Vercel
    /src
      /components      # React Components (ChatWindow, MessageBubble)
      /lib             # Auth hooks (useSupabaseAuth), API callers
      /pages           # Routing pages
      
  /database            # DB Management (Supabase)
    /schema            # SQL table definitions (users, lending data)
    /migrations        # Sequential DB evolutions
    /seed              # Mock data for local testing
    
  /shared-config
    - requirements.txt # Python dependencies for backend
    - package.json     # Node dependencies for frontend
    - .env.example     # Template for SUPABASE_URL, API keys, etc.
    - .gitignore       # Global ignore rules
```

### 6. Environment Structure & Deployment Targeting (MVP)
Since this is an MVP, we will limit the environments to increase velocity:
- **Local:** Local testing setup using `.env` files and `requirements.txt`/`package.json`.
- **Dev / Staging (Render & Vercel Preview):** Ephemeral backend deployed to Render, integrated with Vercel Preview deployments.
- **Prod (Render & Vercel):** Stable production environment deployed on Render (Backend) and Vercel (Frontend), pointing to a dedicated Supabase Prod project.

### 7. Dev Standards & Observability (PoC Relaxed)
- **Source Control:** Trunk-based development into the `main` branch.
- **Code Quality:** Basic linting (`flake8`, `eslint`) and formatting (`black`, `prettier`).
- **Testing:** Prioritizing critical-path End-to-End (E2E) feature verification.
- **Observability:** Standard console logging (stdout/stderr) easily captured by Render. Simple logging of LangGraph tool calls.

### 8. Basic Configuration & CI/CD
- **GitHub Repository:** Code versioned at `https://github.com/vkarmakar500/03_agentic_chatbot.git`.
- **CI/CD:** Native integrations (Vercel GitHub integration for the UI, Render GitHub integration for the API) to automatically build and deploy straight to Dev immediately upon code merge.
