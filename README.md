# ✍️ InkSpace – Blog Platform

A modern and user-friendly blog platform where users can create, publish, edit, and share their thoughts. InkSpace provides a simple space for writers and readers to connect through blogs and comments.

## 🌟 Project Overview

InkSpace is a full-stack web application developed using Python Flask and SQLite. It allows users to register, log in, publish blog posts, manage their own content, and interact with other users through comments.

## 🚀 Features

- **User Registration:** Create a new account securely.
- **User Login & Logout:** Authentication system with password hashing.
- **Create Blog Posts:** Write and publish blog articles.
- **Edit Posts:** Update previously published posts.
- **Delete Posts:** Remove your own blog posts.
- **View Blogs:** Browse published blog posts.
- **Comment System:** Logged-in users can comment on blog posts.
- **Post Ownership:** Only the post author can edit or delete their content.
- **REST API:** API endpoints for managing posts and comments.
- **Responsive Design:** User-friendly interface for different screen sizes.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Framework |
| SQLite | Database |
| HTML5 | Page Structure |
| CSS3 | Styling |
| Werkzeug | Password Hashing |

## 📂 Project Structure

```text
InkSpace_Blog_Platform/
│
├── app.py
├── requirements.txt
├── README.md
├── Procfile
├── runtime.txt
│
├── instance/
│   └── blog.db
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── post_form.html
│   ├── post_detail.html
│   └── error.html
│
└── static/
    └── css/
        └── style.css
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vinsikaboopathi/InkSpace-Blog-Platform.git
```

### 2. Navigate to the Project

```bash
cd InkSpace-Blog-Platform
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🔗 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/posts` | Get all posts |
| POST | `/api/posts` | Create a post |
| GET | `/api/posts/<id>` | Get a specific post |
| PUT | `/api/posts/<id>` | Update a post |
| DELETE | `/api/posts/<id>` | Delete a post |
| POST | `/api/posts/<id>/comments` | Add a comment |

## 🎯 Project Objective

The main objective of InkSpace is to provide a simple blogging environment where users can express their ideas, share knowledge, and interact with other writers through an easy-to-use web platform.

## 👩‍💻 Developer

**Vinsika S B**

GitHub: [@vinsikaboopathi](https://github.com/vinsikaboopathi)

---

⭐ If you find this project useful, consider giving it a star!
