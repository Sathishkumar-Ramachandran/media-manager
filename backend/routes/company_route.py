from flask import Blueprint, request, jsonify
import requests
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Company, CompanyUser, OnboardingEntry, User

company_route = Blueprint("company_route", __name__)

@company_route.route("/", methods=["GET"])
@jwt_required()
def get_user_company():
    user_id = get_jwt_identity()
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    
    if not company_user:
        return jsonify(None), 404
        
    company = Company.query.get(company_user.company_id)
    return jsonify({
        "id": company.id,
        "name": company.name,
        "type": company.type,
        "industry": company.industry,
        "address": company.address,
        "website": company.website
    }), 200

@company_route.route("/", methods=["POST"])
@jwt_required()
def create_or_update_company():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    
    if company_user:
        # Update
        company = Company.query.get(company_user.company_id)
        company.name = data.get('name', company.name)
        company.type = data.get('type', company.type)
        company.industry = data.get('industry', company.industry)
        company.address = data.get('address', company.address)
        company.website = data.get('website', company.website)
        db.session.commit()
        return jsonify({"msg": "Company updated", "id": company.id}), 200
    else:
        # Create
        new_company = Company(
            name=data.get('name'),
            type=data.get('type'),
            industry=data.get('industry'),
            address=data.get('address'),
            website=data.get('website')
        )
        db.session.add(new_company)
        db.session.flush()
        
        new_company_user = CompanyUser(user_id=user_id, company_id=new_company.id, role='admin')
        db.session.add(new_company_user)
        db.session.commit()
        return jsonify({"msg": "Company created", "id": new_company.id}), 201

@company_route.route("/onboarding", methods=["POST"])
@jwt_required()
def submit_onboarding():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    if not company_user:
        return jsonify({"msg": "No company found for user"}), 400
        
    # Get summary from request or generate it via orchestrator if missing
    summary = data.get('summary', '')
    if not summary:
        # Concatenate answers into a single content string to send to orchestrator
        fields = [
            ("What is your primary goal with this topic?", data.get('goal', '')),
            ("What is the content and audience language?", data.get('audience_language', '')),
            ("What is the user demography?", data.get('demography', '')),
            ("Why should they trust you on this topic?", data.get('trust_factor', '')),
            ("What problem, question, or gap will your content solve for them?", data.get('problem_solved', '')),
            ("Who do you want to reach?", data.get('target_audience', '')),
            ("What is your primary goal with this content?", data.get('content_goal', '')),
            ("What value will people consistently gain by following you?", data.get('value_proposition', '')),
            ("What would success look like in 3–6 months?", data.get('success_metrics', '')),
            ("What is your content about?", data.get('content_topics', '')),
            ("Where do you plan to publish most actively?", data.get('publish_channels', '')),
            ("How often can you realistically create content?", data.get('frequency', '')),
        ]
        concatenated = "\n\n".join([f"{label}\n{value}" for label, value in fields])

        try:
            ORCH_URL = os.getenv('ORCHESTRATOR_URL', 'http://localhost:8001')
            resp = requests.post(f"{ORCH_URL}/process", json={"content": concatenated, "task_type": "summarize"}, timeout=30)
            if resp.ok:
                payload = resp.json()
                summary = payload.get('result', '')
        except Exception as e:
            # Log but continue — summary will be empty
            print('Orchestrator call failed:', e)
    
    entry = OnboardingEntry(
        company_id=company_user.company_id,
        goal=data.get('goal'),
        audience_language=data.get('audience_language'),
        demography=data.get('demography'),
        trust_factor=data.get('trust_factor'),
        problem_solved=data.get('problem_solved'),
        target_audience=data.get('target_audience'),
        content_goal=data.get('content_goal'),
        value_proposition=data.get('value_proposition'),
        success_metrics=data.get('success_metrics'),
        content_topics=data.get('content_topics'),
        publish_channels=data.get('publish_channels'),
        frequency=data.get('frequency'),
        summary=summary
    )
    
    db.session.add(entry)
    db.session.commit()
    
    return jsonify({"msg": "Onboarding submitted", "summary": summary}), 201