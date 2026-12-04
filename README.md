# TaskFlow – Project Management Tool

TaskFlow is a web-based Project Management Tool developed using Django. It provides a centralized platform for managing projects, organizing tasks, collaborating with team members, and tracking project activities through real-time notifications.

The application helps teams streamline their workflow, assign responsibilities, monitor task progress, and improve collaboration.

## GitHub Repository

[CodeAlpha_ProjectManagementTool](https://github.com/patekarakshata2006-max/CodeAlpha_ProjectManagementTool)

## Features

### 1. User Authentication
- User Registration
- Secure Login and Logout
- Individual User Accounts

### 2. Project Management
- Create and manage projects
- View project details
- Manage project members
- Add team members using their usernames

### 3. Task Management
- Create and assign tasks
- Set task priorities
- Update task status
- Track task progress
- Organize tasks into:
  - To Do
  - In Progress
  - Completed

### 4. Team Collaboration
- Add members to projects
- Assign tasks to team members
- Collaborate through task comments

### 5. Notification System
- Notifications for task assignments
- Notifications for project activities
- Notifications for comments
- Mark individual notifications as read
- Mark all notifications as read

### 6. Real-Time Updates
- WebSocket integration
- Real-time notifications
- Live project activity updates
- Automatic task board updates

### 7. Dashboard
- Centralized project dashboard
- View projects and tasks
- Track ongoing activities

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django | Web Framework |
| Django Channels | Real-Time Communication |
| Daphne | ASGI Server |
| HTML5 | Webpage Structure |
| CSS3 | Styling and UI Design |
| JavaScript | Frontend Interactions |
| SQLite | Database |
| WebSockets | Real-Time Updates |
| Git & GitHub | Version Control |

## Technology Documentation Links

- [Python](https://www.python.org/)
- [Django Documentation](https://docs.djangoproject.com/)
- [Django Channels](https://channels.readthedocs.io/)
- [Daphne](https://github.com/django/daphne)
- [HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- [CSS](https://developer.mozilla.org/en-US/docs/Web/CSS)
- [JavaScript](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
- [SQLite](https://www.sqlite.org/docs.html)
- [Git](https://git-scm.com/doc)
- [GitHub](https://docs.github.com/)

## Project Structure

```text
CodeAlpha_ProjectManagementTool/
│
├── core/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── consumers.py
│   ├── routing.py
│   ├── urls.py
│   └── admin.py
│
├── taskflow/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── templates/
│   └── core/
│       ├── base.html
│       ├── login.html
│       ├── register.html
│       ├── dashboard.html
│       ├── project_form.html
│       ├── project_detail.html
│       └── notifications.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

Follow these steps to run TaskFlow on your local machine.

### Step 1: Clone the Repository

```bash
git clone https://github.com/patekarakshata2006-max/CodeAlpha_ProjectManagementTool.git
```

### Step 2: Navigate to the Project Directory

```bash
cd CodeAlpha_ProjectManagementTool
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Required Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 7: Start the Development Server

```bash
python manage.py runserver
```

### Step 8: Open the Application

Open your browser and visit:

http://127.0.0.1:8000/

Register an account or log in to start using TaskFlow.

## How the Application Works

1. Register or log in to the application.
2. Access the dashboard.
3. Create a new project.
4. Add team members using their usernames.
5. Create tasks and assign them to project members.
6. Set task priorities and update task statuses.
7. Collaborate through task comments.
8. Receive notifications about relevant project activities.
9. Track project progress through the dashboard and task board.

## Real-Time Communication

TaskFlow uses Django Channels and WebSockets to provide real-time communication.

The application supports:
- Live notification delivery.
- Real-time task updates.
- Project activity updates.
- WebSocket-based communication between connected users.

## Project Information

**Project Name:** TaskFlow – Project Management Tool

**Internship Organization:** CodeAlpha

**Domain:** Web Development

**Project Type:** Full-Stack Web Application

## Author

**Akshata Patekar**

Developed as part of the CodeAlpha Web Development Internship.

## License

This project is developed for educational and internship purposes.

