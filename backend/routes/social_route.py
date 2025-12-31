import os
import requests
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, redirect
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, SocialAccount, CompanyUser

social_route = Blueprint("social_route", __name__)

# Configuration for OAuth Providers (Mocked/Placeholder)
# In production, these should be in .env
PROVIDERS = {
    'linkedin': {
        'auth_url': 'https://www.linkedin.com/oauth/v2/authorization',
        'token_url': 'https://www.linkedin.com/oauth/v2/accessToken',
        'client_id': os.getenv('LINKEDIN_CLIENT_ID', 'mock_linkedin_id'),
        'client_secret': os.getenv('LINKEDIN_CLIENT_SECRET', 'mock_linkedin_secret'),
        'scope': 'r_liteprofile w_member_social',
    },
    'twitter': {
        'auth_url': 'https://twitter.com/i/oauth2/authorize',
        'token_url': 'https://api.twitter.com/2/oauth2/token',
        'client_id': os.getenv('TWITTER_CLIENT_ID', 'mock_twitter_id'),
        'client_secret': os.getenv('TWITTER_CLIENT_SECRET', 'mock_twitter_secret'),
        'scope': 'tweet.read tweet.write users.read',
    },
    # Add others (facebook, instagram, youtube) similarly
}

@social_route.route("/connect/<platform>", methods=["GET"])
@jwt_required()
def connect_social(platform):
    if platform not in PROVIDERS:
        return jsonify({"msg": "Invalid platform"}), 400
    
    provider = PROVIDERS[platform]
    redirect_uri = f"{os.getenv('API_URL', 'http://localhost:5000')}/api/social/callback/{platform}"
    
    # Construct Authorization URL
    # Note: State parameter should be used for security (CSRF) and to pass user_id/company_id
    user_id = get_jwt_identity()
    state = user_id # Simple state for demo
    
    auth_url = f"{provider['auth_url']}?response_type=code&client_id={provider['client_id']}&redirect_uri={redirect_uri}&state={state}&scope={provider['scope']}"
    
    return jsonify({"auth_url": auth_url}), 200

@social_route.route("/callback/<platform>", methods=["GET"])
def callback_social(platform):
    code = request.args.get('code')
    state = request.args.get('state') # user_id
    error = request.args.get('error')
    
    if error:
        return redirect(f"http://localhost:3000/dashboard/social?error={error}")
        
    if platform not in PROVIDERS:
        return redirect("http://localhost:3000/dashboard/social?error=invalid_platform")

    provider = PROVIDERS[platform]
    redirect_uri = f"{os.getenv('API_URL', 'http://localhost:5000')}/api/social/callback/{platform}"
    
    # Exchange code for token
    # In a real scenario, we would make a POST request to provider['token_url']
    # For this demo, we will mock the response if credentials are 'mock_*'
    
    if 'mock_' in provider['client_id']:
        # Mock Success
        access_token = f"mock_{platform}_access_token"
        refresh_token = f"mock_{platform}_refresh_token"
        expires_in = 3600
        platform_user_id = f"mock_{platform}_user_123"
        platform_user_name = f"Mock {platform.capitalize()} User"
    else:
        # Real Request
        try:
            data = {
                'grant_type': 'authorization_code',
                'code': code,
                'redirect_uri': redirect_uri,
                'client_id': provider['client_id'],
                'client_secret': provider['client_secret']
            }
            response = requests.post(provider['token_url'], data=data)
            token_data = response.json()
            
            if 'error' in token_data:
                 return redirect(f"http://localhost:3000/dashboard/social?error={token_data['error']}")
                 
            access_token = token_data.get('access_token')
            refresh_token = token_data.get('refresh_token')
            expires_in = token_data.get('expires_in', 3600)
            
            # Fetch User Info (Mocked here for brevity, would need separate calls per platform)
            platform_user_id = "real_id" 
            platform_user_name = "Real User"
            
        except Exception as e:
            return redirect(f"http://localhost:3000/dashboard/social?error=token_exchange_failed")

    # Save to DB
    # We need to find the company for the user (passed in state)
    user_id = state
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    
    if not company_user:
         return redirect("http://localhost:3000/dashboard/social?error=no_company")
         
    # Check if account already exists
    account = SocialAccount.query.filter_by(company_id=company_user.company_id, platform=platform).first()
    
    if not account:
        account = SocialAccount(
            company_id=company_user.company_id,
            platform=platform
        )
        db.session.add(account)
    
    account.access_token = access_token
    account.refresh_token = refresh_token
    account.token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
    account.platform_account_id = platform_user_id
    account.platform_account_name = platform_user_name
    
    db.session.commit()
    
    return redirect("http://localhost:3000/dashboard/social?success=true")

@social_route.route("/", methods=["GET"])
@jwt_required()
def get_connected_accounts():
    user_id = get_jwt_identity()
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    
    if not company_user:
        return jsonify([]), 200
        
    accounts = SocialAccount.query.filter_by(company_id=company_user.company_id).all()
    
    result = []
    for acc in accounts:
        result.append({
            "id": acc.id,
            "platform": acc.platform,
            "name": acc.platform_account_name,
            "connected_at": acc.created_at
        })
        
    return jsonify(result), 200

@social_route.route("/post", methods=["POST"])
@jwt_required()
def post_content():
    user_id = get_jwt_identity()
    data = request.get_json()
    content = data.get('content')
    platforms = data.get('platforms', []) # List of platform names
    
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    if not company_user:
        return jsonify({"msg": "No company found"}), 400
        
    results = {}
    
    for platform in platforms:
        account = SocialAccount.query.filter_by(company_id=company_user.company_id, platform=platform).first()
        if not account:
            results[platform] = "Not connected"
            continue
            
        # Mock Posting Logic
        # In real app, use account.access_token to call platform API
        if 'mock_' in account.access_token:
            results[platform] = "Success (Mock)"
        else:
            # Implement real posting logic here
            results[platform] = "Failed (Not Implemented)"
            
    return jsonify({"msg": "Posting process completed", "results": results}), 200

@social_route.route("/insights", methods=["GET"])
@jwt_required()
def get_insights():
    user_id = get_jwt_identity()
    company_user = CompanyUser.query.filter_by(user_id=user_id).first()
    
    if not company_user:
        return jsonify({"msg": "No company found"}), 400
        
    accounts = SocialAccount.query.filter_by(company_id=company_user.company_id).all()
    insights = {}
    
    for acc in accounts:
        # Mock Insights
        insights[acc.platform] = {
            "followers": 1200,
            "impressions": 5000,
            "engagement": "4.5%"
        }
        
    return jsonify(insights), 200
