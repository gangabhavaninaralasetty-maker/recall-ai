
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Database extension
db = SQLAlchemy()

# Login management extension
login_manager = LoginManager()

# Redirect unauthenticated users to login
login_manager.login_view = "login"
