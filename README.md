# CloudQuest Task Manager

A full-stack Task Manager Web Application built with Flask + SQLite, deploy-ready for AWS.

## Features

- **User Authentication**: Register, Login, Logout with secure password hashing
- **Task Management**: Full CRUD operations (Create, Read, Update, Delete)
- **Task Features**:
  - Title and description
  - Priority levels (Low, Medium, High)
  - Due date tracking
  - Mark tasks as completed/pending
- **Dashboard**: View all tasks with filtering options
- **Responsive UI**: Bootstrap-based responsive design

## Tech Stack

- **Backend**: Python Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML, CSS (Bootstrap 5), JavaScript
- **Authentication**: Flask-Login (session-based)

## Project Structure

```
cloudquest-taskmanager/
├── app.py                 # Main application file
├── config.py              # Configuration settings
├── models.py              # Database models
├── requirements.txt       # Python dependencies
├── routes/
│   ├── __init__.py       # Blueprint initialization
│   ├── auth.py           # Authentication routes
│   └── tasks.py          # Task management routes
├── templates/
│   ├── base.html         # Base template
│   ├── home.html         # Home page
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # Dashboard with task list
│   └── task_form.html   # Add/Edit task form
├── static/
│   └── css/
│       └── style.css     # Custom styles
└── instance/
    └── site.db           # SQLite database (auto-created)
```

## Local Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project**

2. **Create a virtual environment** (recommended)
   
```
bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   
```

3. **Install dependencies**
   
```
bash
   pip install -r requirements.txt
   
```

4. **Set environment variables** (optional)
   
```
bash
   # On Windows
   set FLASK_APP=app.py
   set FLASK_CONFIG=development
   set SECRET_KEY=your-secret-key
   
   # On macOS/Linux
   export FLASK_APP=app.py
   export FLASK_CONFIG=development
   export SECRET_KEY=your-secret-key
   
```

5. **Run the application**
   
```
bash
   python app.py
   # OR
   flask run
   
```

6. **Open your browser**
   - Navigate to: http://localhost:5000
   - Register a new account
   - Start managing your tasks!

## AWS Deployment

### Option 1: EC2 with Gunicorn + Nginx

#### 1. Launch an EC2 Instance

1. Log in to AWS Console
2. Go to EC2 > Instances > Launch Instance
3. Choose Amazon Linux 2 or Ubuntu Server 20.04
4. Select instance type (t2.micro for free tier)
5. Configure security group:
   - SSH (port 22) - Your IP
   - HTTP (port 80) - Anywhere
   - HTTPS (port 443) - Anywhere
   - Custom TCP (port 8000) - Anywhere (for Gunicorn)
6. Launch and connect via SSH

#### 2. Install Dependencies

```
bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3 python3-pip python3-venv nginx

# Clone your project
git clone <your-repo-url>
cd cloudquest-taskmanager

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

#### 3. Configure Environment Variables

```
bash
# Create .env file
cat > .env << EOF
FLASK_APP=app.py
FLASK_CONFIG=production
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
DATABASE_URL=sqlite:///site.db
EOF
```

#### 4. Set Up Gunicorn

Test Gunicorn:
```
bash
gunicorn --bind 0.0.0.0:8000 app:app
```

Create systemd service:
```
bash
sudo nano /etc/systemd/system/cloudquest.service
```

Add this content:
```
ini
[Unit]
Description=CloudQuest Task Manager
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/cloudquest-taskmanager
Environment="PATH=/home/ubuntu/cloudquest-taskmanager/venv/bin"
ExecStart=/home/ubuntu/cloudquest-taskmanager/venv/bin/gunicorn --bind 127.0.0.1:8000 app:app --workers 3
Restart=always

[Install]
WantedBy=multi-user.target
```

Start the service:
```
bash
sudo systemctl daemon-reload
sudo systemctl start cloudquest
sudo systemctl enable cloudquest
```

#### 5. Configure Nginx

Create Nginx configuration:
```
bash
sudo nano /etc/nginx/sites-available/cloudquest
```

Add this content:
```
nginx
server {
    listen 80;
    server_name your-domain-or-ip;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/ubuntu/cloudquest-taskmanager/static;
    }
}
```

Enable the site:
```
bash
sudo ln -s /etc/nginx/sites-available/cloudquest /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

#### 6. Set Up SSL (Optional with Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

### Option 2: AWS Elastic Beanstalk

#### 1. Prepare Your Application

Create `.ebextensions` directory:
```
bash
mkdir -p .ebextensions
```

Create configuration file:
```
bash
cat > .ebextensions/python.config << EOF
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app:app
  aws:elasticbeanstalk:environment:proxy:staticfiles:
    /static: static
EOF
```

Create `application.py` (EB entry point):
```
python
from app import app as application

if __name__ == "__main__":
    application.run()
```

Update `requirements.txt` to include:
```
# ... existing requirements ...
ebcli==3.20.10
```

#### 2. Deploy with EB CLI

```
bash
# Install EB CLI
pip install awsebcli

# Initialize EB application
eb init -p python-3.11 cloudquest-taskmanager --region us-east-1

# Create environment and deploy
eb create cloudquest-prod --instance-type t2.micro

# For subsequent deployments
eb deploy
```

#### 3. Configure Environment Variables

In EB Console:
1. Go to Configuration > Software > Environment properties
2. Add:
   - `SECRET_KEY`: Your secret key
   - `FLASK_CONFIG`: production

---

## Migrating from SQLite to AWS RDS MySQL

### 1. Create RDS MySQL Instance

1. Go to RDS Console > Create database
2. Choose MySQL
3. Select Free Tier template
4. Set DB instance identifier, master username, password
5. Create database named `cloudquest`

### 2. Update Application

Install MySQL driver:
```
bash
pip install pymysql
```

Update `config.py`:
```
python
class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://username:password@host:3306/cloudquest'
```

Set environment variable:
```
bash
# Local
export DATABASE_URL='mysql+pymysql://user:password@rds-endpoint:3306/cloudquest'

# EB
# Add in EB Console > Configuration > Environment properties
DATABASE_URL=mysql+pymysql://user:password@rds-endpoint:3306/cloudquest
```

### 3. Migrate Data

```
bash
# Export SQLite data
python -c "
from app import app, db
from models import User, Task
import json

with app.app_context():
    users = User.query.all()
    tasks = Task.query.all()
    
    # Export to JSON (manual migration)
    print('Users:', len(users))
    print('Tasks:', len(tasks))
"
```

---

## Production Considerations

1. **Security**
   - Change SECRET_KEY in production
   - Enable HTTPS (SSL/TLS)
   - Use environment variables for sensitive data
   - Set `DEBUG = False` in production

2. **Database**
   - Use RDS for production database
   - Regular backups
   - Connection pooling

3. **Performance**
   - Use Gunicorn with multiple workers
   - Enable static file caching
   - Consider using CDN for assets

4. **Monitoring**
   - Set up CloudWatch logs
   - Configure alerts for errors
   - Monitor application health

## License

MIT License - Feel free to use this project for learning and deployment.

## Author

CloudQuest Team
