# Event Ticket Booking System

A full-stack app to manage events and book tickets.

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, JWT
- **Frontend:** React, TypeScript, Tailwind CSS

## Run the backend

    cd backend
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Mac/Linux: cp .env.example .env
    python seed_admin.py admin@example.com <password of 8+ characters>
    uvicorn app.main:app --reload

Set `JWT_SECRET` in `.env` to a long random value. API docs: http://localhost:8000/docs

## Run the frontend

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## Tests

    cd backend
    pytest --cov=app --cov-report=term-missing
    cd ../frontend && npm test

The latest results are in [test-report.txt](test-report.txt).

## Design decisions

- Routers handle HTTP and services hold the business rules.
- Seats are checked and reduced in one SQL statement, to prevent overselling.
- Prices are whole rupees. Times are stored in UTC.
- An event with bookings cannot be deleted.

## Known limitations

- No database migrations; tables are created at startup.
- Frontend tests cover only the event card.
- On free hosting, the SQLite data resets when the server restarts.

## Screenshots

![Events](screenshots/events.png)
![My bookings](screenshots/bookings.png)
![Admin form](screenshots/admin.png)

## My AI Usage

**Tool used:** Claude (Anthropic).

**How it was used:** Claude planned the project and wrote the backend code, the backend tests, the frontend and the first draft of this README. I set up the project, ran the tests and committed the steps. The chat history is in `prompts/`.

**My reflection:** AI let me build a tested full-stack app in a few hours, far faster than I could have alone. Claude wrote most of the code, so my work was running each step, checking the test results, fixing terminal and Git mistakes and testing the app in the browser. I still need to study the code to fully own it, especially how booking prevents overselling. Next time I would write more of the logic myself, use smaller test-first steps and add database migrations.
