<div align="center">

 # User Session Management Application

**NoSQL Module — Final Project**

![Python](https://img.shields.io/badge/Python-3.13-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0.3-black?style=flat-square&logo=flask)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green?style=flat-square&logo=mongodb)
![bcrypt](https://img.shields.io/badge/Security-bcrypt-red?style=flat-square)
![Bootstrap](https://img.shields.io/badge/UI-Bootstrap_5-purple?style=flat-square&logo=bootstrap)

*Faculté des Sciences et Techniques de Tanger — Cycle Ingénieur LSI (S2)*  
*Module : Not Only SQL | Prof. A. ZOUHAIR | 2025/2026*

</div>

---

## Overview

A secure, full-stack web application for managing user sessions built with **Flask** and **MongoDB Atlas**. The application provides end-to-end user lifecycle management — from account registration to session tracking — with a focus on security, traceability, and clean architecture.

### Key Features

- **Secure Authentication** — Password hashing with bcrypt, protected routes via custom decorator
- **Session Tracking** — Automatic session creation on login, logout timestamp recording, duration calculation
- **Session History** — Per-user history with date, duration, and IP address
- **Admin Panel** — Global view of all users and active/past sessions
- **Dual Database Support** — MongoDB Atlas (cloud) and local MongoDB

---

## Tech Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Language | Python | 3.13 |
| Web Framework | Flask | 3.0.3 |
| Database | MongoDB Atlas | 8.0 |
| ODM/Driver | PyMongo | 4.7.2 |
| Password Hashing | bcrypt | 4.1.3 |
| Frontend | Jinja2 + Bootstrap | 5.3 |
| Environment | python-dotenv | 1.0.1 |

---

## Architecture

### Global architecture

```mermaid
graph TD
    subgraph Client["🌐 Client Layer (Browser)"]
        A[HTML / Bootstrap UI]
    end

    subgraph Flask["⚙️ Flask Application Layer"]
        B[app.py]
        C[routes/auth.py\nRegister · Login · Logout]
        D[routes/sessions.py\nCreate · Close · History]
        E[routes/admin.py\nUsers · Sessions panel]
        F[config.py — get_db]
    end

    subgraph MongoDB["🍃 MongoDB Atlas — session_manager"]
        G[(utilisateurs\nnom · email · hash · role)]
        H[(sessions\nuser_id · timestamps · IP)]
    end

    A -->|HTTP Request| B
    B --> C & D & E
    C & D & E --> F
    F -->|pymongo| G
    F -->|pymongo| H
    G & H -->|JSON documents| F
    B -->|HTTP Response| A
```

---

### Authentication flow

```mermaid
sequenceDiagram
    actor User as 👤 User
    participant Flask as ⚙️ Flask (auth.py)
    participant DB as 🍃 MongoDB Atlas

    Note over User,DB: Register
    User->>Flask: POST /register (nom, email, password)
    Flask->>Flask: Validate + bcrypt.hash(password)
    Flask->>DB: insert_one() → utilisateurs
    Flask-->>User: redirect → /login

    Note over User,DB: Login
    User->>Flask: POST /login (email, password)
    Flask->>DB: find_one(email) → utilisateurs
    DB-->>Flask: user document
    Flask->>Flask: bcrypt.checkpw() ✓
    Flask->>Flask: session["user_id"] = id
    Flask->>DB: insert_one() → sessions (date_connexion, IP)
    Flask-->>User: redirect → /dashboard

    Note over User,DB: Protected route
    User->>Flask: GET /dashboard
    Flask->>Flask: @login_required → check session cookie
    Flask-->>User: 200 OK / 302 → /login

    Note over User,DB: Logout
    User->>Flask: GET /logout
    Flask->>Flask: session.clear()
    Flask->>DB: update_one() → sessions (date_deconnexion, durée)
    Flask-->>User: redirect → /login
```

---

## Project Structure

```
projet_sessions/
│
├── app.py                  # Flask application entry point
├── config.py               # MongoDB connection & database initialization
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (never commit this)
├── .env.example            # Environment variables template
│
├── routes/                 # Backend logic — one file per feature
│   ├── __init__.py
│   ├── auth.py             # Register / Login / Logout + @login_required
│   ├── sessions.py         # Session lifecycle & history
│   └── admin.py            # Admin panel routes
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Base layout with Bootstrap navbar
│   ├── index.html          # Landing page
│   ├── register.html       # Registration form
│   ├── login.html          # Login form
│   ├── dashboard.html      # User dashboard (private)
│   ├── history.html        # Session history table
│   └── admin.html          # Admin panel
│
└── static/
    ├── css/                # Custom stylesheets
    └── js/                 # Custom scripts
```

---

## Getting Started

### Prerequisites

- Python 3.9+
- A MongoDB Atlas account (free tier) **or** a local MongoDB instance
- Git

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/ouhaddousara/user-session-manager.git
cd user-session-manager
```

**2. Create and activate a virtual environment**
```bash
# macOS / Linux / WSL2
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Configure environment variables**
```bash
cp .env.example .env
# Open .env and fill in your MONGO_URI and SECRET_KEY
```

**5. Verify the database connection**
```bash
python config.py
# Expected output: Connection successful!
```

**6. Run the application**
```bash
python app.py
# → http://127.0.0.1:5000
```

---

## Environment Variables

Create a `.env` file at the project root based on `.env.example`:

```env
# MongoDB Atlas connection string
MONGO_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/session_manager?retryWrites=true&w=majority

# Database name
MONGO_DB_NAME=session_manager

# Flask secret key — generate with: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=your_random_secret_key_here
```

> **Security note:** Never commit your `.env` file. It is listed in `.gitignore` by default.

---

## Database Schema

### Collection — `utilisateurs`

```json
{
  "_id": "ObjectId",
  "nom": "Ouhaddou",
  "prenom": "Sara",
  "email": "sara@example.com",
  "mot_de_passe_hache": "$2b$12$...",
  "date_inscription": "2025-06-16",
  "role": "user"
}
```

### Collection — `sessions`

```json
{
  "_id": "ObjectId",
  "utilisateur_id": "ObjectId",
  "date_connexion": "2025-06-16T09:42:00",
  "date_deconnexion": "2025-06-16T10:15:00",
  "adresse_ip": "192.168.1.10",
  "duree_secondes": 1980
}
```

### Indexes

| Collection | Field | Type |
|-----------|-------|------|
| `utilisateurs` | `email` | Unique |
| `sessions` | `utilisateur_id` | Ascending |
| `sessions` | `date_connexion` | Descending |

---

## Key MongoDB Queries

```python
# Insert a new user
db.utilisateurs.insert_one({ "nom": "...", "email": "...", ... })

# Find user by email
db.utilisateurs.find_one({ "email": email })

# Create a session on login
db.sessions.insert_one({ "utilisateur_id": user_id, "date_connexion": now, ... })

# Close session on logout
db.sessions.update_one(
    { "_id": session_id },
    { "$set": { "date_deconnexion": now, "duree_secondes": duration } }
)

# Get user session history (most recent first)
db.sessions.find({ "utilisateur_id": user_id }).sort("date_connexion", -1)
```

---

## Team

| Name | Role | Responsibility |
|------|------|---------------|
| **Sara Ouhaddou** | P1 — Project Lead & DevOps | MongoDB Atlas setup, project structure, GitHub |
| **Adnane Biyoud** | P2 — Backend Auth | Register, login, logout, `@login_required` |
| **Acher El Hatimi** | P3 — Backend Sessions | Session lifecycle, history, duration calculation |
| **Salma Ait Sioui** | P4 — Frontend | HTML templates, Bootstrap UI, flash messages |
| **Alaa Korchi** | P5 — Admin & QA | Admin panel, testing, final report |

---

## Contributing (Team Workflow)

```bash
# Each member works on their own branch
git checkout -b feature/auth        # P2
git checkout -b feature/sessions    # P3
git checkout -b feature/frontend    # P4
git checkout -b feature/admin       # P5

# Commit and push your work
git add routes/auth.py
git commit -m "feat: implement user registration with bcrypt"
git push origin feature/auth

# Open a Pull Request on GitHub → Sara reviews and merges
```

---

## License

Academic project — Faculté des Sciences et Techniques de Tanger, 2025/2026.
