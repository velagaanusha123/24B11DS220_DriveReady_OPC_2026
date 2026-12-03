# 🏋️ FitPilot AI – Agentic Gym Management System

An AI-powered gym management platform that combines intelligent gym administration with personalized fitness assistance. FitPilot AI uses a conversational AI agent to understand natural-language requests, retrieve gym information, and perform supported management operations through database-connected tools.

## 📌 Problem Statement

Traditional gym management systems often require administrators to navigate multiple pages and manually perform tasks such as registering members, managing memberships, tracking attendance, scheduling appointments, and monitoring payments.

This process can become time-consuming and difficult to manage as the gym grows.

**FitPilot AI** addresses this problem by introducing an AI-powered conversational interface where administrators can interact with the gym management system using natural language instead of manually navigating every operation.

## 🎯 Project Objectives

- Simplify gym administration through conversational AI.
- Automate routine gym management operations.
- Provide quick access to member and trainer information.
- Track memberships, attendance, appointments, and payments.
- Support workout planning and fitness progress tracking.
- Generate useful reports from stored gym data.
- Reduce repetitive administrative work.

## ✨ Key Features

### 1. AI-Powered Gym Assistant
- Understands natural-language instructions.
- Answers questions about gym records.
- Uses database-connected tools to retrieve information.
- Selects relevant tools based on the user's request.
- Asks for missing information when required.

### 2. Member Management
- Register new gym members.
- Retrieve member information.
- Search and view member records.
- Update supported member details.

### 3. Membership Management
- Create and manage memberships.
- Track membership plans and expiry dates.
- Check active, expired, and upcoming membership expirations.

### 4. Attendance Management
- Record member attendance.
- Retrieve attendance history.
- View daily attendance information.
- Identify inactive members.

### 5. Trainer Management
- Add trainers.
- View the complete trainer list.
- Retrieve trainer contact information and specializations.

### 6. Appointment Management
- Schedule training appointments.
- Retrieve appointment information.
- Update or cancel supported appointments.

### 7. Payment Management
- Record member payments.
- Retrieve payment information.
- Track pending and completed payments.
- View revenue reports.

### 8. Fitness Management
- Create workout plans.
- Record workout activities.
- Set fitness goals.
- Track workout progress and history.

### 9. Reports and Analytics
- View gym dashboard statistics.
- Analyze monthly revenue.
- Monitor attendance trends.
- Review membership and appointment information.

## 🤖 How the AI Agent Works

FitPilot AI uses an agent-based architecture that allows the language model to select and invoke tools according to the user's request.

**Working Flow:**

1. The administrator enters a request using natural language.
2. The AI agent interprets the request and identifies the required task.
3. The agent selects the appropriate database-connected tool.
4. The selected tool retrieves information or prepares a database operation.
5. For supported write operations, the system displays an action preview.
6. The administrator reviews and confirms the operation.
7. The database is updated after confirmation.
8. The AI agent communicates the result in a conversational response.

### Example Interactions

| User Prompt | Expected Agent Action |
|---|---|
| Give me all the trainers list | Retrieve trainer records |
| How many active members do we have? | Count active members |
| Show today's attendance | Retrieve today's attendance |
| Find members whose memberships expire soon | Check membership expiry |
| Register a new member named Alice | Prepare member registration |
| Record a payment of ₹2,000 | Prepare payment entry |
| Create a beginner workout plan | Prepare a workout plan |
| Show this month's revenue | Retrieve revenue information |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| LangChain | AI agent and tool integration |
| Groq API | Large Language Model inference |
| SQLite | Database management |
| Pandas | Data handling and analysis |
| Plotly | Interactive data visualizations |
| Pydantic | Structured data validation |

## 🏗️ Project Structure

```text
FitPilot_AI/
│
├── app.py
│
├── modules/
│   ├── __init__.py
│   ├── agent.py
│   ├── actions.py
│   └── database.py
│
├── data/
│   └── fitpilot.db
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### File Description

- **app.py:** Main Streamlit application and user interface.
- **agent.py:** Defines the conversational AI agent and its database-connected tools.
- **actions.py:** Handles supported management operations, validation, previews, and execution.
- **database.py:** Handles SQLite database initialization and CRUD operations.
- **fitpilot.db:** Stores gym management and fitness-related information.
- **.env:** Stores API credentials securely.
- **requirements.txt:** Contains the project's Python dependencies.

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later
- Visual Studio Code
- Git
- Groq API key

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
```

### Step 2: Navigate to the Project

```bash
cd FitPilot_AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own Groq API key.

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## 🔐 Safety and Data Management

- API credentials are stored in environment variables.
- Gym records are stored locally using SQLite.
- Supported database modifications require administrator confirmation.
- Action previews allow administrators to review proposed changes before execution.
- Input validation helps prevent invalid database operations.

**Note:** This application is designed as an administrator-facing gym management system. Authentication and production deployment security should be added before exposing it publicly.

## 🚀 Future Enhancements

- Voice-based gym management.
- Member-facing fitness assistant.
- Personalized workout recommendations.
- Nutrition and meal planning assistance.
- Advanced gym performance analytics.
- Automated membership renewal reminders.
- Email and WhatsApp notifications.
- Role-based authentication for administrators and trainers.
- Improved conversational memory and multi-step task execution.

## 🎓 Project Purpose

FitPilot AI demonstrates how Agentic AI can be integrated with a real-world management application. Instead of functioning only as a question-answering chatbot, the system uses tools to interact with structured gym data and assist with administrative workflows.

The project explores the practical application of Large Language Models, AI agents, database integration, and conversational automation.

---

**Project Name:** FitPilot AI  
**Category:** Agentic AI / Gym Management / Fitness Technology  
**Interface:** Streamlit  
**Database:** SQLite  
**AI Integration:** LangChain + Groq