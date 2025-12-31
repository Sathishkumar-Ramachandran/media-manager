from flask import Blueprint, request, jsonify
from models import db, User, Company, CompanyUser
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

auth_route = Blueprint("auth_route", __name__)

@auth_route.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({"msg": "Bad email or password"}), 401

        access_token = create_access_token(identity=str(user.id))
        
        # Check if user has a company
        company_user = CompanyUser.query.filter_by(user_id=user.id).first()
        has_company = company_user is not None
        
        return jsonify(access_token=access_token, has_company=has_company), 200
    except Exception as e:
        print(f"Login Error: {str(e)}")
        return jsonify({"msg": f"Internal Server Error: {str(e)}"}), 500


@auth_route.route("/signup", methods=["POST"])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    company_name = data.get('company_name')

    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "User already exists"}), 400

    hashed_password = generate_password_hash(password)
    new_user = User(email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.flush() # Get user ID

    if company_name:
        new_company = Company(name=company_name)
        db.session.add(new_company)
        db.session.flush() # Get company ID
        
        new_company_user = CompanyUser(user_id=new_user.id, company_id=new_company.id, role='admin')
        db.session.add(new_company_user)

    db.session.commit()

    access_token = create_access_token(identity=str(new_user.id))
    return jsonify(access_token=access_token), 201