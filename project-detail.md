# Media Manager - Technical Product Overview

## 1. Problem Statement
Modern companies struggle to maintain a consistent and high-quality social media presence across multiple platforms and languages. The challenges include:
- **Content Fatigue**: Difficulty in constantly generating fresh, engaging script ideas.
- **Localization Barriers**: High cost and complexity in translating and dubbing content for global audiences.
- **Fragmented Workflows**: Disconnected tools for drafting, scheduling, and analyzing content.

**Media Manager** solves this by providing an all-in-one SaaS platform that leverages **Agentic AI** to automate the creative process, from ideation to multilingual audio production and scheduling.

## 2. Technical Architecture

The platform follows a modern microservices-inspired architecture, containerized with Docker for consistent deployment.

### **Frontend (User Experience)**
- **Framework**: Next.js 13+ (App Router) with TypeScript.
- **Styling**: Tailwind CSS for responsive design.
- **State Management**: React Server Components & Client Hooks.
- **Key Features**:
  - **Studio Interface**: Real-time interaction with AI agents for script generation.
  - **Audio Players**: Integrated playback for original and translated audio tracks.
  - **Dashboard**: Analytics visualization and calendar views.

### **Backend Services**

#### **A. Core API Service (Flask)**
- **Role**: Central business logic, user management, and data persistence.
- **Stack**: Python (Flask), SQLAlchemy, Flask-JWT-Extended.
- **Database**: PostgreSQL (NeonDB) for structured data (Users, Companies, Content, Social Accounts).
- **Responsibilities**:
  - Authentication & Authorization.
  - Company Onboarding & Profile Management.
  - Content CRUD operations.
  - Social Media OAuth flow handling.

#### **B. AI Agent Service (FastAPI)**
- **Role**: Specialized high-performance service for AI orchestration.
- **Stack**: Python (FastAPI), Google GenAI SDK (Gemini), Google ADK.
- **Responsibilities**:
  - **Agentic Workflow**: Orchestrates multi-turn conversations to refine content ideas.
  - **Translation Engine**: Context-aware translation of scripts into target languages (Spanish, French, German, Hindi).
  - **Audio Synthesis**:
    - **Primary**: ElevenLabs API for high-quality neural voice cloning.
    - **Fallback**: Google Cloud Text-to-Speech for reliability.
  - **Streaming**: Supports real-time event streaming for responsive UI feedback.

### **Infrastructure**
- **Containerization**: Docker & Docker Compose for service orchestration.
- **External Integrations**:
  - **Google Gemini**: LLM for reasoning and content generation.
  - **ElevenLabs / GCP**: Audio synthesis pipelines.
  - **Social Platforms**: LinkedIn, Twitter (X) APIs.

## 3. Key Capabilities

### **1. Agentic Content Creation**
Unlike simple text generators, Media Manager uses an **Agentic Workflow**. Users interact with an AI "Creative Director" that:
- Asks clarifying questions to understand tone and audience.
- Iteratively refines scripts based on feedback.
- Structures content specifically for social media formats (hooks, body, CTA).

### **2. Multilingual Dubbing Studio**
A complete localization suite that allows creators to go global instantly:
- **One-Click Translation**: Instantly translate approved scripts into major languages.
- **Automated Dubbing**: Generates natural-sounding audio for every translation.
- **Quality Control**: Filters out internal AI metadata (e.g., "parts=None") to ensure clean text and audio output.

### **3. Strategic Onboarding**
The platform "learns" the company's identity through an AI-driven questionnaire, capturing:
- Brand Voice & Tone.
- Target Audience Demographics.
- Key Marketing Goals.
This context is injected into every subsequent AI interaction to ensure brand consistency.

### **4. Content Management**
- **Unified Dashboard**: View recent activity and performance stats.
- **Calendar View**: Visual pipeline of scheduled posts.
- **Social Connections**: Secure OAuth linking for social accounts.

## 4. Scope

### **Current Scope (MVP)**
- **User System**: Secure Auth (Login/Signup) and Company Profiling.
- **Creation Suite**: AI Script Generation, Translation, and Audio Synthesis.
- **Data Management**: PostgreSQL storage for all content assets.
- **UI/UX**: Fully responsive Dashboard, Studio, and Settings pages.

### **Future Roadmap**
- **Automated Publishing**: Direct API posting to LinkedIn/X upon schedule trigger.
- **Video Generation**: AI-driven video creation to match the generated audio.
- **Deep Analytics**: Post-performance tracking (likes, shares, impressions) fed back into the AI to improve future content.
