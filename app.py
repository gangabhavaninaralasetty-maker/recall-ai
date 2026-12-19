
from flask import Flask, jsonify

from config import Config
from extensions import db, login_manager, csrf, limiter


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Import database models
    from models import User, Ticket, Message, Feedback

    # Register authentication blueprint
    from routes.auth_routes import auth
    app.register_blueprint(auth)

    # Register customer blueprint
    from routes.customer_routes import customer
    app.register_blueprint(customer)

    # Register admin blueprint
    from routes.admin_routes import admin
    app.register_blueprint(admin)

    @app.route("/")
    def home():
        return jsonify({
            "project": "RecallAI",
            "message": "AI Customer Support Agent is running!",
            "status": "success"
        })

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
