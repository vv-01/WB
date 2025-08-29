# 🌱 Wellbeing API (FastAPI + SQLite + Ollama)

A modern API for wellbeing check-ins, journaling, and dashboard analytics powered by FastAPI, SQLite, and local LLMs (Ollama).

## 🚀 Features

- User check-ins (energy, mood, confidence, notes)
- Journals with AI-powered sentiment, summary, and reframing
- Dashboard with recent activity and analysis
- Questionnaire support

## 📚 Project Structure

    wellbeing-api/
    │
    ├── app/              # FastAPI app modules
    │   ├── models/       # Database models
    │   ├── schemas/      # Pydantic schemas
    │   ├── routes/       # API route definitions
    │   └── utils/        # Helper functions (AI, sentiment, etc.)
    │
    ├── seed.py           # DB seeding script
    ├── main.py           # API entry point
    ├── requirements.txt  # Dependencies
    └── run_all.bat       # One-click setup for Windows

## 🖥️Prerequisites

- Python 3.10+
- pip (comes with Python)
- Ollama (Download Ollama)
- (Optional) GPU + CUDA for faster AI inference

## ⚡ Quickstart (Windows, Mac, Linux)

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/wellbeing-api.git
   cd wellbeing-api

   ```

2. **Create & activate a virtual environment**

- Windows (CMD):

  ```bash
   python -m venv venv
   venv\Scripts\activate

  ```

- Mac/Linux:
  ```bash
   python3 -m venv venv
   source venv/bin/activate
  ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt

   ```

4. **Install & pull Ollama model**

- Download and install [Ollama](https://ollama.com/download)
- Pull the required model (e.g. mistral):
  ```bash
   ollama pull mistral
  ```

5. **Seed the database**

   ```bash
    python seed.py

   ```

6. **Run the API server**
   ```bash
    uvicorn main:app --reload
   ```

## Environment Variables

To run this project, you will need to add the following environment variables to your .env file

`USE_GPU`
keep it 1 for gpu 0 for cpu

## 📚 API Reference

---

### 📥 Create a Check-in

**Endpoint:** `POST /checkin`  
**Description:** Submit a new daily check-in for a user.

| Parameter    | Type   | Description                       |
| ------------ | ------ | --------------------------------- |
| `user_id`    | int    | Required. User ID                 |
| `energy`     | int    | Required. Energy level (1-10)     |
| `mood`       | string | Required. Mood description        |
| `confidence` | int    | Required. Confidence level (1-10) |
| `note`       | string | Optional. Additional notes        |

---

### 📓 Create a Journal Entry

**Endpoint:** `POST /journal`  
**Description:** Submit a journal entry and receive AI-powered sentiment, summary, and reframing.

| Parameter | Type   | Description            |
| --------- | ------ | ---------------------- |
| `user_id` | int    | Required. User ID      |
| `content` | string | Required. Journal text |

---

### 📊 Get Dashboard for User

**Endpoint:** `GET /dashboard/{user_id}`  
**Description:** Retrieve recent check-ins, journal analysis, and insights for a user.

| Parameter | Type | Description       |
| --------- | ---- | ----------------- |
| `user_id` | int  | Required. User ID |

---

### 🧾 Get All Questionnaires

**Endpoint:** `GET /questionnaires`  
**Description:** Retrieve all available wellbeing questionnaires.

_No parameters required._

---

### 📝 Submit Answers to Questionnaire

**Endpoint:** `POST /questionnaire/submit`  
**Description:** Submit a user's answers to a questionnaire.

| Parameter          | Type  | Description                |
| ------------------ | ----- | -------------------------- |
| `user_id`          | int   | Required. User ID          |
| `questionnaire_id` | int   | Required. Questionnaire ID |
| `answers`          | array | Required. List of answers  |

---

### 👥 Get All Users

**Endpoint:** `GET /users`  
**Description:** Retrieve a list of all registered users.

_No parameters required._

---

### 🔍 Get User by ID

**Endpoint:** `GET /users/{id}`  
**Description:** Retrieve a single user's data by their ID.

| Parameter | Type | Description       |
| --------- | ---- | ----------------- |
| `id`      | int  | Required. User ID |

---

## 📄 License

This project is licensed under the MIT License.
