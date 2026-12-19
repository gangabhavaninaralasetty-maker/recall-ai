
from flask import Flask, jsonify, redirect, url_for
from flask_login import current_user

from config import Config
from extensions import db, login_manager, csrf, limiter


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    from models import User, Ticket, Message, Feedback

    from routes.auth_routes import auth
    from routes.customer_routes import customer
    from routes.admin_routes import admin

    app.register_blueprint(auth)
    app.register_blueprint(customer)
    app.register_blueprint(admin)

    @app.route("/")
    def home():
        if current_user.is_authenticated:
            if current_user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("customer.dashboard"))

        return redirect(url_for("auth.login"))

    @app.route("/health")
    def health():
        return jsonify({
            "status": "healthy",
            "database": "configured"
        })

    with app.app_context():
        db.create_all()
        print("RecallAI database tables created successfully!")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
