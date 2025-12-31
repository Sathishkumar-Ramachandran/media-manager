# Media Manager SaaS Application Documentation

## 1. Project Overview
Media Manager is a SaaS application designed to help companies manage their social media presence. It includes features for user authentication, company onboarding, dashboard analytics, and social media account integration.

## 2. Tech Stack

### Backend
- **Language:** Python 3.10+
- **Framework:** Flask
- **Database ORM:** SQLAlchemy
- **Authentication:** Flask-JWT-Extended
- **Database:** PostgreSQL (NeonDB)

### Frontend
- **Framework:** Next.js 13+ (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **Icons:** Lucide React

## 3. Database Schema

The database schema consists of the following tables:

- **users**: Stores user credentials and basic information.
- **companies**: Stores company profiles.
- **company_users**: Links users to companies with specific roles (e.g., admin, member).
- **social_accounts**: Stores connected social media accounts (LinkedIn, Twitter, etc.) and their access tokens.
- **onboarding_entries**: Stores detailed onboarding data for companies, such as goals, target audience, and content strategy.

*See `backend/schema.sql` for the full SQL definitions.*

## 4. API Endpoints

### Authentication (`/api/auth`)
- `POST /register`: Register a new user.
- `POST /login`: Authenticate a user and receive a JWT.
- `GET /me`: Get current user details (protected).

### Company (`/api/company`)
- `POST /onboarding`: Submit onboarding data for a company.
- `GET /dashboard-stats`: Get statistics for the dashboard (protected).

### Social Media (`/api/social`)
- `GET /connect/<platform>`: Initiate OAuth flow for a platform.
- `GET /callback/<platform>`: Handle OAuth callback.
- `GET /accounts`: List connected accounts.
- `POST /post`: Post content to a connected platform.

### System
- `GET /api/health`: Check database connection status.

## 5. Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL Database

### Backend Setup
1. Navigate to `backend/`.
2. Create a virtual environment: `python -m venv venv`.
3. Activate the environment.
4. Install dependencies: `pip install -r requirements.txt`.
5. Create a `.env` file with `DATABASE_URL` and `JWT_SECRET_KEY`.
6. Run the server: `python main.py`.

### Frontend Setup
1. Navigate to `media-manager-ui/`.
2. Install dependencies: `npm install`.
3. Run the development server: `npm run dev`.

## 6. Project Structure
```
/
├── backend/                # Flask API
│   ├── agents/             # AI Agents (Future)
│   ├── routes/             # API Routes
│   ├── main.py             # App Entry Point
│   ├── models.py           # Database Models
│   └── schema.sql          # SQL Schema
└── media-manager-ui/       # Next.js Frontend
    ├── app/                # App Router Pages
    ├── components/         # React Components
    └── public/             # Static Assets
```
