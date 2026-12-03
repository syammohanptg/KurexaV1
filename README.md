# 🩺 Kurexa Assistant — README

AI-powered symptom analysis with a Streamlit UI, FastAPI backend, MySQL 8 storage, and GPT-based reasoning.

**What's in this README**
- **Architecture diagram** (Mermaid)
- **User roles & features**
- **API reference** (endpoints, auth, examples)
- **Technical components** and interactions
- **Run & deploy** instructions

**Project layout**
```
.
├── config.py          # Application configuration (DB, API keys)
├── requirements.txt
├── start.bat
├── start.sh
├── api/               # FastAPI backend
│   └── main.py
├── db/                # SQLAlchemy models + DB init
│   └── models.py
└── ui/                # Streamlit frontend
        └── app.py
```

**Architecture**

```mermaid
flowchart TB
    subgraph CLIENT["Presentation Layer"]
        Browser["Web Browser"]
        Streamlit["Streamlit UI<br/>ui/app.py"]
    end

    subgraph APPLICATION["Application Layer"]
        FastAPI["FastAPI REST API<br/>api/main.py"]
        Auth["JWT Authentication"]
        Prompt["Prompt & Feature Builder"]
        SymptomService["Symptom Analysis Service"]
        AdminService["User & Feature Administration"]
    end

    subgraph DATA["Data Layer"]
        SQLAlchemy["SQLAlchemy ORM"]
        MySQL[("MySQL 8<br/>Schema: kurexa")]
        Tables[("users · feature_flags<br/>symptom_checks · diagnosed_conditions<br/>home_remedies · doctor_recommendations")]
    end

    subgraph EXTERNAL["External Services"]
        OpenAI["OpenAI Chat Completions API"]
        Places["Google Places API<br/>Optional"]
    end

    Browser -->|HTTPS / browser session| Streamlit
    Streamlit -->|HTTP JSON + Bearer JWT| FastAPI
    FastAPI --> Auth
    FastAPI --> Prompt
    FastAPI --> SymptomService
    FastAPI --> AdminService

    Prompt --> SymptomService
    SymptomService -->|Constructed prompt| OpenAI
    OpenAI -->|JSON symptom analysis| SymptomService
    SymptomService -->|Optional nearby-doctor lookup| Places

    Auth --> SQLAlchemy
    SymptomService --> SQLAlchemy
    AdminService --> SQLAlchemy
    SQLAlchemy --> MySQL
    MySQL --- Tables

    style CLIENT fill:#eef6ff,stroke:#3b82f6
    style APPLICATION fill:#fff7ed,stroke:#f59e0b
    style DATA fill:#ecfccb,stroke:#22c55e
    style EXTERNAL fill:#fdf2f8,stroke:#d946ef
```

**Data-flow diagram**

```mermaid
flowchart LR
    User(["End User / Administrator"])

    subgraph P1["Processes"]
        AuthProcess["1.0 Authenticate<br/>Register / Login"]
        SymptomProcess["2.0 Analyze Symptoms"]
        HistoryProcess["3.0 Retrieve History"]
        AdminProcess["4.0 Manage Users & Features"]
    end

    subgraph D1["Data Stores"]
        Users[("D1: users")]
        Features[("D2: feature_flags")]
        Checks[("D3: symptom_checks")]
        Children[("D4: diagnosed_conditions<br/>D5: home_remedies<br/>D6: doctor_recommendations")]
    end

    OpenAI2["OpenAI API"]
    Places2["Google Places API"]

    User -->|Credentials / profile| AuthProcess
    AuthProcess -->|Validated credentials / JWT| User
    AuthProcess <-->|Read / create users| Users

    User -->|Symptoms and optional enabled features| SymptomProcess
    Features -->|Enabled feature configuration| SymptomProcess
    SymptomProcess -->|AI prompt| OpenAI2
    OpenAI2 -->|Structured JSON response| SymptomProcess
    SymptomProcess -->|Optional specialist lookup| Places2
    Places2 -->|Nearby doctor data| SymptomProcess
    SymptomProcess -->|Save symptoms, risk and result| Checks
    SymptomProcess -->|Save conditions, remedies and doctors| Children
    SymptomProcess -->|Analysis response| User

    User -->|History request| HistoryProcess
    Checks -->|Symptom summaries| HistoryProcess
    Children -->|Related analysis details| HistoryProcess
    HistoryProcess -->|History and detail response| User

    User -->|Feature or user changes| AdminProcess
    AdminProcess <-->|Create, update or disable users| Users
    AdminProcess <-->|Enable or disable features| Features
    AdminProcess -->|Administration response| User

    style P1 fill:#fff7ed,stroke:#f59e0b
    style D1 fill:#ecfccb,stroke:#22c55e
```

**Sequence diagram**

```mermaid
sequenceDiagram
    participant U as User (Streamlit)
    participant S as Streamlit UI
    participant A as FastAPI
    participant G as OpenAI
    participant D as MySQL

    U->>S: Submit symptoms / login
    S->>A: POST /symptom-check (Bearer token)
    A->>D: Validate user and enabled features
    D-->>A: User and feature data
    A->>G: Send feature-controlled JSON prompt
    G-->>A: JSON symptom-analysis response
    A->>D: Persist SymptomCheck and child records
    D-->>A: Check and related-record IDs
    A-->>S: Structured analysis JSON
    S-->>U: Render conditions, remedies and doctors
```

**User roles & features**

- **End user**: register/login, submit symptom descriptions, view results and history.
- **Admin**: everything end users can do plus: manage users, toggle feature flags, enable/disable functionality.

Active features (admin-controlled via `/features` and admin UI):
- `possible_conditions`: return top possible conditions with probability and severity.
- `home_remedies`: safe home-care suggestions.
- `doctor_recommendations`: specialist recommendations (+nearby doctors if Places API configured).
- `risk_indicator`: Low / Moderate / High urgency indicator.
- `history_tracking`: persist and show past checks.

**API Reference (summary)**

Authentication: OAuth2 password flow with JWT. Obtain token from `/auth/login` using form-data `username` (email) and `password`. Use the returned `access_token` as `Authorization: Bearer <token>` for protected endpoints.

- POST `/auth/register` — Register new user
    - Body: `{ "email": string, "password": string, "full_name": string }`
    - Returns: `{ message, user_id }` (201)

- POST `/auth/login` — Login (OAuth2 form)
    - Form fields: `username` (email), `password`
    - Response (TokenResponse):
        ```json
        {
            "access_token": "<jwt>",
            "token_type": "bearer",
            "is_admin": false,
            "full_name": "...",
            "user_id": 1
        }
        ```

- PATCH `/users/me` — Save the authenticated user's personal information
    - Body: `{ "full_name": string, "age": integer, "gender": string, "date_of_birth": "YYYY-MM-DD" }`
    - These fields are returned by `/auth/login` and prefilled on the Personal Information screen.

- GET `/features` — List feature flags (public)
    - Response: `[ { "key": "possible_conditions", "label": "...", "enabled": true }, ... ]`

- PATCH `/admin/features/{key}` — Toggle feature (Admin only)
    - Body: `{ "is_enabled": true|false }`

- GET `/admin/users` — List users (Admin only)
- POST `/admin/users` — Create user (Admin only)
- PATCH `/admin/users/{user_id}/toggle` — Enable/disable user (Admin only)

- POST `/symptom-check` — Main AI endpoint (Authenticated)
    - Body example:
        ```json
        {
            "symptoms": "I have a sore throat and mild fever",
            "previous_health_issues": "High blood pressure",
            "questionnaire": {
                "symptom_onset": "3–7 days ago",
                "pain_description": "Not applicable",
                "symptom_locations": ["Throat"],
                "triggers": [],
                "relief_factors": ["Rest"],
                "symptom_trend": "Staying the same",
                "taking_medication": "No",
                "flu_like_symptoms": ["Mild fever (99°F–100.4°F / 37.2°C–38°C)"],
                "allergies": "",
                "medical_conditions": "High blood pressure",
                "symptom_description": "I have a sore throat and mild fever"
            }
        }
        ```
    - `symptoms`, `previous_health_issues`, and `questionnaire` are optional for API clients. The UI collects symptom selections on the first screen and optional allergies, medical conditions, and a free-text description on the second.
    - Behavior: The server saves the complete questionnaire with the symptom check before calling the analysis service, so answers remain in history if analysis fails. It includes user-reported answers in the AI prompt and, on success, persists related `DiagnosedCondition` / `HomeRemedy` / `DoctorRecommendation` rows and returns:
        ```json
        {
            "check_id": 123,
            "features": ["possible_conditions","home_remedies","risk_indicator"],
            "result": { /* JSON shaped by the enabled features */ },
            "created_at": "2026-06-08T12:34:56.789Z"
        }
        ```

- GET `/history` — List recent checks for current user (Authenticated)
- GET `/history/{check_id}` — Full detail for check (Authenticated)
    - Both history endpoints include the saved questionnaire responses for each check.

- GET `/health` — Health check (public)

Notes:
- The server uses `config.API_SECRET_KEY` to sign JWTs and `OAuth2PasswordBearer` for dependency injection.
- GPT call is performed in `api/main.py` via `call_openai()` and expects JSON-only responses.

**Data model (high level)**
- `users`: id, email, password_hash, full_name, age, gender, date_of_birth, is_admin, is_active, created_at
- `feature_flags`: feature_key, label, is_enabled
- `symptom_checks`: user_id, symptoms, intake_data (JSON questionnaire answers), raw_result (JSON), risk_level, created_at
- `diagnosed_conditions`, `home_remedies`, `doctor_recommendations` — linked to checks

See schema and init logic in `db/models.py`.

**Technical components**

- Frontend: Streamlit (`ui/app.py`) — user flows, login/register, admin panel, rendering results.
- Backend: FastAPI (`api/main.py`) — REST endpoints, JWT auth, prompt construction, persistence.
- DB: MySQL 8 (`kurexa` schema, PyMySQL/SQLAlchemy) — models and `init_db()` seed logic in `db/models.py`.
- GPT/LLM: OpenAI API called from backend (`call_openai()`), model configured in `config.py`.
- Optional: Google Places API for nearby doctors.

**Interaction flow (quick)**
1. User signs in/registers via Streamlit UI which calls `/auth/login` or `/auth/register`.
2. After signing in, the user completes or reviews the Personal Information screen; name, age, gender, and date of birth are saved to the account and prefilled on later sign-ins.
3. User completes the two-screen symptom questionnaire. Symptom selections appear on the first screen; allergies, existing medical conditions, and a free-text symptom description are optional on the second screen. Answers can be revisited before submission.
4. UI POSTs `/symptom-check` with a Bearer token; the backend includes the provided answers in the AI prompt and saves them with the check.
5. Backend receives JSON-only reply, saves the reported details with the check, and returns structured results.
6. UI shows a pie chart with a distinct color for each possible condition and its reported percentage centered in the slice, alongside remedies, risk badge, and nearby doctors (if available). Slice sizes are normalized for display; model estimates may overlap and need not total 100%.

Questionnaire answers are saved with each symptom check and displayed in the user's health history.

**Run / Dev instructions**

1. Update `config.py` (DB connection string, `OPENAI_API_KEY`, and `API_SECRET_KEY`).
2. Set `MYSQL_PASSWORD=admin` (or the password for `root`) and configure optional API keys before starting the app.
3. Ensure MySQL 8 local instance **MySQL80** is running on `localhost:3306` and that the `kurexa` schema exists.
4. Create & activate a Python venv and install dependencies:

```bash
python -m venv .venv
.venv\\Scripts\\activate   # Windows
# or: source .venv/bin/activate  # mac/linux
pip install -r requirements.txt
```

5. Start the API and UI (two terminals):

```bash
# Terminal 1 — API
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload

# Terminal 2 — UI
streamlit run ui/app.py --server.port 8501
```

Or use the provided launchers `start.bat` / `start.sh`.

**Useful URLs**
- Streamlit UI: http://localhost:8501
- FastAPI OpenAPI: http://127.0.0.1:8080/docs
- Health: http://127.0.0.1:8080/health

**Environment variables**

Set these in the terminal before starting the application. They override the defaults in `config.py`:

```powershell
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="admin"
$env:MYSQL_DATABASE="kurexa"
$env:API_HOST="127.0.0.1"
$env:API_PORT="8080"
$env:STREAMLIT_PORT="8501"
$env:API_SECRET_KEY="replace-with-a-long-random-secret"
$env:OPENAI_API_KEY="your-openai-api-key"
$env:GOOGLE_PLACES_API_KEY="your-google-places-api-key"
```

PowerShell example for starting the application:

```powershell
$env:MYSQL_PASSWORD="admin"
$env:API_SECRET_KEY="replace-with-a-long-random-secret"
$env:OPENAI_API_KEY="your-openai-api-key"
.\.venv\Scripts\Activate.ps1
.\start.bat
```

**Original SQL Server migration source**

| Setting | Value |
|---|---|
| SQL Server instance | `localhost\\SQLEXPRESS` |
| Source database | `HealthAI` |
| Authentication | Windows trusted connection |
| Migration script | `migrate_sql_to_mysql.py` |

Keep database and API passwords out of source control on shared or production systems. For production, use environment variables or a secret manager rather than plaintext values in `config.py` or this README.

**Security & production tips**
- Do not commit secrets. Prefer environment variables or a secret manager.
- Replace `API_SECRET_KEY` with a secure random string.
- Use HTTPS and a reverse proxy for production deployments.
- Limit CORS origins instead of `allow_origins=["*"]` in `api/main.py`.

**Where to look in the codebase**
- API routes and prompt logic: [api/main.py](api/main.py)
- DB models & seeding: [db/models.py](db/models.py)
- Streamlit UI and user flows: [ui/app.py](ui/app.py)
- Configuration: [config.py](config.py)

---

If you want, I can:
- add an OpenAPI example for the `/symptom-check` payload with a curl snippet,
- convert the Mermaid diagrams into PNG and add to repo, or
- create a minimal docker-compose for quick local deployment.

Tell me which of these you'd like next.
