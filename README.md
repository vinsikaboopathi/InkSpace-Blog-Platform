# InkSpace – Blog Platform with Comments

A responsive full-stack blogging platform built with **Python Flask, SQLite, HTML, CSS and JavaScript**.

## Features
- User registration, login and logout
- Secure password hashing
- Create, edit and delete your own blog posts
- Public blog feed and individual post pages
- Comment section for signed-in users
- Ownership checks to prevent editing/deleting another user's posts
- RESTful JSON API for posts and comments
- SQLite database integration; tables are created automatically
- Responsive UI

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment (optional but recommended):

   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS/Linux:
   source venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000`.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/posts` | List all posts |
| POST | `/api/posts` | Create a post (login required; JSON body: `title`, `content`) |
| GET | `/api/posts/<id>` | Get one post and its comments |
| PUT | `/api/posts/<id>` | Update your own post (login required) |
| DELETE | `/api/posts/<id>` | Delete your own post (login required) |
| POST | `/api/posts/<id>/comments` | Add a comment (login required; JSON body: `content`) |

The API uses the same browser session authentication as the web interface.

## Deployment notes

- Set `SECRET_KEY` to a long random value in your hosting provider's environment variables.
- Set `DATABASE_PATH` to a persistent disk path if deploying to a host with ephemeral filesystems.
- The default SQLite database is stored in `instance/blog.db`.
- For production use with multiple application instances, use a managed database such as PostgreSQL.
