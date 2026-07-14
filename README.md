# Student Management System — Web App (Python + Frontend)

A full-stack version of the Student Management System: a **Flask**
backend (`app.py`) serving a REST API, backed by a JSON file for
storage, with the chalkboard-ledger frontend (`templates/index.html`)
talking to it via `fetch()`.

> This is a deliberate step beyond the original "core Python only, no
> Flask" assignment — built because you asked to connect the frontend
> to a real Python backend so it can be deployed and shared as a link.
> The original CLI version (`Student_Management_System/` with
> `main.py`, `student.py`, `functions.py`) is separate and untouched.

---

## Project Structure

```
Student_Management_WebApp/
│
├── app.py                 # Flask backend + REST API
├── requirements.txt        # Python dependencies (just Flask)
├── templates/
│   └── index.html           # Frontend (HTML/CSS/JS), calls the API
├── students_data.json        # Auto-created on first run — your data
└── README.md
```

## API Endpoints

| Method | URL                      | Purpose                        |
|--------|--------------------------|---------------------------------|
| GET    | `/api/students`          | List all students               |
| POST   | `/api/students`          | Add a new student                |
| PUT    | `/api/students/<roll>`   | Update a student's details        |
| DELETE | `/api/students/<roll>`   | Delete a student                   |

---

## 1. Run it locally first

```bash
cd Student_Management_WebApp
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. Data is saved to
`students_data.json` in this folder and reloads automatically the
next time you start the server.

---

## 2. Deploy it to get a public link

The Flask dev server (`python app.py`) is fine for testing, but isn't
meant for the public internet. Here are two free ways to get a real
shareable link. Both detect Flask automatically from `requirements.txt`.

### Option A — Render.com (recommended, free tier)

1. Push this folder to a GitHub repository.
2. Go to https://render.com → **New** → **Web Service** → connect
   your GitHub repo.
3. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Add `gunicorn` to `requirements.txt` first (it's the production
   server Render needs — see note below).
5. Click **Deploy**. Render gives you a public URL like
   `https://your-app-name.onrender.com`.

**Note:** Render's free tier "spins down" after inactivity, so the
first request after a while takes a few seconds to wake up.

### Option B — PythonAnywhere (free, always-on, no credit card)

1. Create a free account at https://www.pythonanywhere.com.
2. Upload this whole folder (Files tab, or `git clone` your repo via
   their Bash console).
3. Go to the **Web** tab → **Add a new web app** → choose **Flask**
   → point it at `app.py`.
4. Reload the web app. You get a link like
   `https://yourusername.pythonanywhere.com`.

---

## 3. Before deploying: one small production change

`app.py` currently ends with:

```python
if __name__ == "__main__":
    app.run(debug=True)
```

For Render (Option A), you don't call `app.run()` directly — Gunicorn
imports `app` and runs it, so add `gunicorn` to `requirements.txt`:

```
Flask==3.1.3
gunicorn==22.0.0
```

For PythonAnywhere (Option B), you can leave `app.py` as-is; their
system handles running it for you through their Web tab.

---

## Data persistence note

All student data lives in `students_data.json` **on the server**, not
in the visitor's browser. That means every visitor to your deployed
link sees and edits the same shared list — good for a class roster
one teacher manages, but keep in mind there's no per-user login or
separation of data. Adding accounts/authentication is a natural next
step if multiple people need their own separate lists.
