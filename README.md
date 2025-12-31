# Media Manager SaaS

A production-grade SaaS application with Next.js frontend and Flask backend.

## Structure

- `backend/`: Flask API with SQLAlchemy and JWT Auth.
- `media-manager-ui/`: Next.js 13+ App Router frontend.

## Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local dev)
- Python 3.9+ (for local dev)

## Getting Started

### Using Docker

1. Build and run the containers:
   ```bash
   docker-compose up --build
   ```
2. Access the frontend at `http://localhost:3000`.
3. Access the backend API at `http://localhost:5000`.

### Local Development

#### Backend

1. Navigate to `backend/`:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the server:
   ```bash
   python main.py
   ```

#### Agent Service (Agentic AI)

1. Navigate to `a2a_social_media/`:
   ```bash
   cd a2a_social_media
   ```
2. Install dependencies (ensure you have `google-genai-sdk` and `fastapi` installed):
   ```bash
   pip install -r requirements.txt
   ```
3. Run the server:
   ```bash
   python api_server.py
   ```
   The Agent Service runs on `http://localhost:8001`.

## Features

- **Agentic Content Creation**: Interactive AI workflow to define and generate content scripts.
- **Content Studio**: Manage scripts, generate audio (ElevenLabs), and translate content.
- **Content Calendar**: Schedule and visualize your content pipeline.

   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Features

- **Authentication**: JWT-based Login and Signup.
- **Onboarding**: Company details and AI-driven questionnaire.
- **Dashboard**: Protected routes with side navigation.
- **Database**: PostgreSQL (configured via `.env`).

## Environment Variables

Ensure `backend/.env` is configured with `DB_URL` and `JWT_SECRET_KEY`.
