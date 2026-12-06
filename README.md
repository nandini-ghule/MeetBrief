# MeetBrief 🎯

**AI-Powered Meeting Intelligence Platform**

MeetBrief transforms raw meeting transcripts into structured, actionable meeting briefs using Generative AI. It helps teams capture important discussions, extract decisions, identify action items, and maintain organized meeting records.

## 🚀 Features

- **AI-Powered Meeting Analysis:** Generate structured meeting reports from raw transcripts using Groq LLM inference.
- **Executive Summaries:** Convert lengthy discussions into concise summaries.
- **Action Item Extraction:** Identify tasks, assignees, and deadlines.
- **Decision Tracking:** Extract important decisions made during meetings.
- **Meeting History:** Store and retrieve previous meeting reports.
- **Action Item Management:** Retrieve, filter, edit, and update task statuses.
- **Persistent Storage:** Store meeting records and action items using SQLite.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Flask | REST API development |
| Groq API | LLM inference |
| SQLite | Database management |
| HTML, CSS, JavaScript | Frontend development |

## ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/nandini-ghule/MeetBrief.git
cd MeetBrief
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the application

```bash
python app.py
```

The backend will be available at:

`http://127.0.0.1:5000`

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/analyze` | Analyze a meeting transcript |
| GET | `/api/meetings` | Retrieve meeting history |
| GET | `/api/meetings/<id>` | Retrieve an individual meeting |
| DELETE | `/api/meetings/<id>` | Delete a meeting |
| GET | `/api/action-items` | Retrieve and filter action items |
| PATCH | `/api/action-items/<id>` | Update an action item |

## 📁 Project Structure

```text
MeetBrief/
│
├── database/
│   └── db.py
│
├── instance/
├── services/
│   └── ai_service.py
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
├── uploads/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
└── README.md
```

## 🔮 Future Enhancements

- Interactive analytics dashboard
- Audio-to-text transcription
- Meeting recording uploads
- User authentication
- Exportable meeting reports
- Collaborative task management

## 📌 Project Status

**Currently in Development.**

MeetBrief is being developed incrementally, starting with its AI-powered backend, database integration, and REST APIs, followed by its frontend and additional features.

---

**Built with Python, Flask, and Generative AI.**
