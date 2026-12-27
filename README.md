# Employee Management System API

A RESTful backend API built with **FastAPI**, **SQLAlchemy**, **Pydantic**, and **SQLite** to manage employee records (`id`, `name`, `age`, `department`, `salary`).

This project isn't just a working API—it's also my learning log as I understand how backend architecture, ORMs, dependency injection, and database sessions actually work under the hood.

---

## 🛠️ Tech Stack

- **FastAPI** — Web framework for building API endpoints and automatic docs (`/docs`)
- **Uvicorn** — ASGI server to run the FastAPI app
- **SQLAlchemy** — ORM (Object-Relational Mapper) to interact with SQLite using Python classes instead of raw SQL
- **Pydantic** — Request/response data validation
- **SQLite** — Lightweight, file-based database (`employee.db`)

---

## 📁 Project Structure

```text
Backend_Project/
├── app/
│   ├── database.py      # Database engine, SessionLocal, and Base setup
│   ├── models.py        # SQLAlchemy ORM database table models
│   ├── schemas.py       # Pydantic schemas for request/response validation
│   └── main.py          # FastAPI app instance, get_db(), and API routes
├── .gitignore           # Excludes venv/, __pycache__/, and employee.db
├── requirements.txt     # Project dependencies
└── README.md

```
## 🚀 How to Run Locally

1. Create and activate a virtual environment

    python -m venv venv
    venv\Scripts\activate   # On Windows

2. Install dependencies

    pip install -r requirements.txt

3. Run the server

    uvicorn app.main:app --reload

4. Explore the API docs

    Open http://127.0.0.1:8000/docs in your browser to test every endpoint interactively with Swagger UI.


## 📌 API Endpoints
```text
Method	        Endpoint	         Description
GET	                /	             Health check / welcome message
POST	        /employees	         Create a new employee record
GET	            /employees	         Fetch all employees
GET	            /employees/{emp_id}	 Fetch a single employee by ID (returns 404 if not found)
PUT	            /employees/{emp_id}	 Fully update an employee's details
DELETE	        /employees/{emp_id}	 Delete an employee by ID
```
## 🧠 What I Learned & Doubts I Cleared

Since I built this step-by-step while learning backend development, I kept track of the exact questions I had and what I learned from them:

1. What does models.Base.metadata.create_all(bind=engine) actually do?
    This line in main.py acts as the table builder for the database. Without it, employee.db would just be an empty file with no tables.

    models: Points to models.py where the ORM classes (Employee) live.

    Base: The parent class from declarative_base() that registers any inheriting class as a table.

    .metadata: A catalog attached to Base that keeps track of every table's schema (table name, columns, data types, primary keys).

    .create_all(bind=engine): Runs CREATE TABLE IF NOT EXISTS ... against the SQLite database connected to engine.

Two key takeaways:

    It is safe to run on every server restart—existing tables and data are not wiped or recreated.

    It does not alter existing columns. If a new column is added later to models.py, the old employee.db has to be deleted and rebuilt (or updated with a migration tool like Alembic).

2. How do get_db() and Depends(get_db) work?
    They create a private, temporary database session for each incoming API request and clean it up automatically once the request finishes:

Python
    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    When a route has db: Session = Depends(get_db), FastAPI calls get_db() before running the endpoint.

    yield db pauses get_db() and lends the session to the route so it can run queries.

    finally: db.close() always runs afterward—even if the endpoint crashes with an error—preventing locked databases or leaked connections.

    Using one global db = SessionLocal() would risk cross-request collisions and thread-safety errors in SQLite.

3. Why separate models.py and schemas.py?
    models.py (SQLAlchemy) defines how data is stored in the actual database table.

    schemas.py (Pydantic) defines how data is validated when it enters or leaves the API.