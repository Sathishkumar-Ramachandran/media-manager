import os
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from models import db
from routes.auth_route import auth_route
from routes.company_route import company_route
from routes.social_route import social_route
from routes.content_route import content_route
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Config
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DB_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'super-secret-key') # Change this in production

# Initialize Extensions
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True, allow_headers=["Content-Type", "Authorization"])
db.init_app(app)
jwt = JWTManager(app)

# Register Blueprints
app.register_blueprint(auth_route, url_prefix='/api/auth')
app.register_blueprint(company_route, url_prefix='/api/company')
app.register_blueprint(social_route, url_prefix='/api/social')
app.register_blueprint(content_route, url_prefix='/api/content')

@app.route("/api/health", methods=["GET"])
def health_check():
    try:
        # Test DB connection
        db.session.execute(db.text("SELECT 1"))
        return {"status": "healthy", "db": "connected"}, 200
    except Exception as e:
        return {"status": "unhealthy", "db": str(e)}, 500

# Create Tables
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)