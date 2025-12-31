from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Content, CompanyUser
from models import ContentVersion, LocaleVariant, Asset, AudioTrack, Caption, Schedule, AgentSession, Insight, User
import requests
import os
import uuid
import base64
from sqlalchemy.orm import joinedload
from datetime import datetime

content_route = Blueprint("content_route", __name__)

@content_route.before_request
def log_request_info():
    if request.method != 'OPTIONS':
        print(f"--- Request to {request.path} ---")
        # print(f"Headers: {request.headers}") # Uncomment for full headers
        auth = request.headers.get('Authorization')
        print(f"Authorization Header: {auth}")

def get_current_company_id(user_id):
    try:
        uid = int(user_id)
    except:
        return None
    company_user = CompanyUser.query.filter_by(user_id=uid).first()
    if company_user:
        return company_user.company_id
    return None

@content_route.route("/", methods=["GET"])
@jwt_required()
def get_contents():
    user_id = get_jwt_identity()
    print(f"User ID from JWT: {user_id}")
    company_id = get_current_company_id(user_id)
    
    if not company_id:
        return jsonify({"msg": "User does not belong to any company"}), 404
        
    contents = Content.query.filter_by(company_id=company_id).order_by(Content.created_at.desc()).all()
    
    result = []
    for content in contents:
        result.append({
            "id": content.id,
            "title": content.title,
            "body": content.body,
            "media_url": content.media_url,
            "status": content.status,
            "scheduled_at": content.scheduled_at.isoformat() if content.scheduled_at else None,
            "created_at": content.created_at.isoformat(),
            "updated_at": content.updated_at.isoformat() if content.updated_at else None
        })
        
    return jsonify(result), 200

@content_route.route("/", methods=["POST"])
@jwt_required()
def create_content():
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    
    if not company_id:
        return jsonify({"msg": "User does not belong to any company"}), 404
        
    data = request.get_json()
    
    scheduled_at = None
    if data.get('scheduled_at'):
        try:
            scheduled_at = datetime.fromisoformat(data.get('scheduled_at').replace('Z', '+00:00'))
        except ValueError:
            pass

    new_content = Content(
        company_id=company_id,
        title=data.get('title'),
        body=data.get('body'),
        media_url=data.get('media_url'),
        status=data.get('status', 'draft'),
        scheduled_at=scheduled_at
    )
    
    db.session.add(new_content)
    db.session.commit()
    
    return jsonify({"msg": "Content created", "id": new_content.id}), 201

# --- Orchestration: Start Agentic AI Content Creation Flow ---
@content_route.route("/create_flow", methods=["POST"])
@jwt_required()
def create_content_flow():
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    data = request.get_json()
    
    # Optionally create a Content row if not provided
    content_id = data.get("content_id")
    if not content_id:
        content = Content(
            company_id=company_id,
            title=data.get("title", "Untitled"),
            status="draft"
        )
        db.session.add(content)
        db.session.commit()
        content_id = content.id
    else:
        content = Content.query.filter_by(id=content_id, company_id=company_id).first()
        if not content:
            return jsonify({"msg": "Content not found"}), 404
            
    # Create AgentSession
    agent_session = AgentSession(
        company_id=company_id,
        user_id=user_id,
        session_state="questionnaire",
        questions={}, # Will store session_id here
        answers={},
        logs=[]
    )
    db.session.add(agent_session)
    db.session.commit()
    
    # Call A2A/Gemini Orchestrator (internal API)
    # We use the agent_session.id to create a stable session ID for the agent
    external_session_id = f"session_{agent_session.id}"
    
    orchestrator_url = os.getenv("A2A_ORCHESTRATOR_URL", "http://localhost:8001/chat")
    payload = {
        "session_id": external_session_id,
        "message": data.get("start_prompt", "I want to create new content.")
    }
    
    try:
        resp = requests.post(orchestrator_url, json=payload, timeout=30)
        if resp.status_code == 200:
            result = resp.json()
            response_text = result.get("response")
            
            # Store the external session ID and the initial response
            agent_session.questions = {
                "external_session_id": external_session_id,
                "initial_response": response_text
            }
            agent_session.logs.append({
                "role": "agent", 
                "content": response_text, 
                "timestamp": datetime.utcnow().isoformat()
            })
            db.session.commit()
    except Exception as e:
        agent_session.logs.append({"error": str(e)})
        db.session.commit()
        
    return jsonify({
        "agent_session_id": agent_session.id,
        "content_id": content_id,
        "status": agent_session.session_state,
        "response": agent_session.questions.get("initial_response")
    }), 201

# --- AgentSession: Submit Answers, Progress, Finalize ---
@content_route.route("/agent_session/<int:session_id>/answers", methods=["POST"])
@jwt_required()
def submit_agent_answers(session_id):
    user_id = get_jwt_identity()
    session = AgentSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"msg": "Session not found"}), 404
        
    data = request.get_json()
    user_answer = data.get("answers") # Expecting a string or dict
    
    # Update session
    session.answers = {"last_answer": user_answer} # Simplified
    session.logs.append({
        "role": "user", 
        "content": str(user_answer), 
        "timestamp": datetime.utcnow().isoformat()
    })
    session.session_state = "in-progress"
    db.session.commit()
    
    # Call orchestrator to continue chat
    external_session_id = session.questions.get("external_session_id", f"session_{session.id}")
    orchestrator_url = os.getenv("A2A_ORCHESTRATOR_URL", "http://localhost:8001/chat")
    
    payload = {
        "session_id": external_session_id,
        "message": str(user_answer)
    }
    
    try:
        resp = requests.post(orchestrator_url, json=payload, timeout=60)
        if resp.status_code == 200:
            result = resp.json()
            agent_response = result.get("response")
            
            session.logs.append({
                "role": "agent", 
                "content": agent_response, 
                "timestamp": datetime.utcnow().isoformat()
            })
            db.session.commit()
            
            return jsonify({
                "status": "success", 
                "response": agent_response
            }), 200
    except Exception as e:
        session.logs.append({"error": str(e)})
        db.session.commit()
        return jsonify({"status": "error", "msg": str(e)}), 500
    
    return jsonify({"status": "error"}), 500

@content_route.route("/agent_session/<int:session_id>", methods=["GET"])
@jwt_required()
def get_agent_session(session_id):
    user_id = get_jwt_identity()
    session = AgentSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not session:
        return jsonify({"msg": "Session not found"}), 404
    return jsonify({
        "id": session.id,
        "state": session.session_state,
        "questions": session.questions,
        "answers": session.answers,
        "logs": session.logs
    }), 200

# --- Versioning ---
@content_route.route("/<int:content_id>/versions", methods=["POST"])
@jwt_required()
def create_content_version(content_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    content = Content.query.filter_by(id=content_id).first()
    if not content:
        return jsonify({"msg": "Content not found"}), 404
    version = ContentVersion(
        content_id=content_id,
        author_id=user_id,
        script_text=data.get("script_text"),
        ai_generated=data.get("ai_generated", False),
        meta_data=data.get("meta_data", {})
    )
    db.session.add(version)
    db.session.commit()
    return jsonify({"msg": "Version created", "id": version.id}), 201

@content_route.route("/<int:content_id>/versions", methods=["GET"])
@jwt_required()
def get_content_versions(content_id):
    versions = ContentVersion.query.filter_by(content_id=content_id).order_by(ContentVersion.created_at.desc()).all()
    return jsonify([
        {
            "id": v.id,
            "created_at": v.created_at.isoformat(),
            "ai_generated": v.ai_generated
        } for v in versions
    ]), 200

@content_route.route("/<int:content_id>/versions/<int:version_id>", methods=["GET"])
@jwt_required()
def get_content_version(content_id, version_id):
    version = ContentVersion.query.options(joinedload(ContentVersion.locale_variants)).filter_by(id=version_id, content_id=content_id).first()
    if not version:
        return jsonify({"msg": "Version not found"}), 404
    return jsonify({
        "id": version.id,
        "script_text": version.script_text,
        "ai_generated": version.ai_generated,
        "metadata": version.meta_data,
        "locales": [
            {
                "id": lv.id,
                "locale": lv.locale,
                "translated_script": lv.translated_script,
                "status": lv.status,
                "audio_tracks": [
                    {
                        "id": at.id,
                        "url": at.url,
                        "voice": at.voice,
                        "status": at.status
                    } for at in lv.audio_tracks
                ]
            } for lv in version.locale_variants
        ]
    }), 200

# --- Asset Management ---
@content_route.route("/assets/<int:asset_id>", methods=["GET"])
@jwt_required()
def get_asset(asset_id):
    asset = Asset.query.filter_by(id=asset_id).first()
    if not asset:
        return jsonify({"msg": "Asset not found"}), 404
    return jsonify({
        "id": asset.id,
        "type": asset.type,
        "url": asset.url,
        "metadata": asset.meta_data
    }), 200

@content_route.route("/assets/<int:asset_id>", methods=["DELETE"])
@jwt_required()
def delete_asset(asset_id):
    asset = Asset.query.filter_by(id=asset_id).first()
    if not asset:
        return jsonify({"msg": "Asset not found"}), 404
    db.session.delete(asset)
    db.session.commit()
    return jsonify({"msg": "Asset deleted"}), 200

# --- Schedule Management ---
@content_route.route("/schedules", methods=["POST"])
@jwt_required()
def create_schedule():
    user_id = get_jwt_identity()
    data = request.get_json()
    schedule = Schedule(
        content_id=data.get("content_id"),
        variant_id=data.get("variant_id"),
        publish_at=datetime.fromisoformat(data.get("publish_at")),
        channels=data.get("channels", {}),
        recurrence=data.get("recurrence"),
        status="scheduled"
    )
    db.session.add(schedule)
    db.session.commit()
    return jsonify({"msg": "Schedule created", "id": schedule.id}), 201

@content_route.route("/schedules", methods=["GET"])
@jwt_required()
def get_schedules():
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    
    # 1. Get explicit Schedules
    schedules = db.session.query(Schedule).join(Content).filter(Content.company_id == company_id).all()
    
    # 2. Get Content with scheduled_at (simple scheduling)
    # We might want to exclude content that already has a schedule to avoid duplicates, 
    # but for now let's show everything to ensure visibility.
    contents_scheduled = Content.query.filter(
        Content.company_id == company_id, 
        Content.scheduled_at.isnot(None)
    ).all()

    result = []
    
    # Add Schedules
    for s in schedules:
        result.append({
            "id": f"sched_{s.id}", # Unique ID for frontend
            "content_id": s.content_id,
            "variant_id": s.variant_id,
            "publish_at": s.publish_at.isoformat(),
            "channels": s.channels,
            "recurrence": s.recurrence,
            "status": s.status,
            "title": s.content.title,
            "type": "schedule"
        })
        
    # Add Content Schedules
    for c in contents_scheduled:
        # Check if this content already has a schedule at the exact same time to avoid obvious dupes
        # (This is a simple heuristic)
        is_duplicate = any(
            s.content_id == c.id and s.publish_at == c.scheduled_at 
            for s in schedules
        )
        
        if not is_duplicate:
            result.append({
                "id": f"cont_{c.id}", # Unique ID
                "content_id": c.id,
                "variant_id": None,
                "publish_at": c.scheduled_at.isoformat(),
                "channels": {}, # Default/All channels
                "recurrence": None,
                "status": c.status, # Use content status
                "title": c.title,
                "type": "content_date"
            })

    return jsonify(result), 200

# --- Insights ---
@content_route.route("/insights/<int:content_id>", methods=["GET"])
@jwt_required()
def get_insights(content_id):
    insights = Insight.query.filter_by(content_id=content_id).all()
    return jsonify([
        {"id": i.id, "metrics": i.metrics, "collected_at": i.collected_at.isoformat()} for i in insights
    ]), 200

@content_route.route("/<int:content_id>", methods=["GET"])
@jwt_required()
def get_content(content_id):
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    
    content = Content.query.filter_by(id=content_id, company_id=company_id).first()
    
    if not content:
        return jsonify({"msg": "Content not found"}), 404
        
    return jsonify({
        "id": content.id,
        "title": content.title,
        "body": content.body,
        "media_url": content.media_url,
        "status": content.status,
        "scheduled_at": content.scheduled_at.isoformat() if content.scheduled_at else None,
        "created_at": content.created_at.isoformat(),
        "updated_at": content.updated_at.isoformat() if content.updated_at else None
    }), 200

@content_route.route("/<int:content_id>", methods=["PUT"])
@jwt_required()
def update_content(content_id):
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    
    content = Content.query.filter_by(id=content_id, company_id=company_id).first()
    
    if not content:
        return jsonify({"msg": "Content not found"}), 404
        
    data = request.get_json()
    
    if 'title' in data:
        content.title = data['title']
    if 'body' in data:
        content.body = data['body']
    if 'media_url' in data:
        content.media_url = data['media_url']
    if 'status' in data:
        content.status = data['status']
    if 'scheduled_at' in data:
        try:
            content.scheduled_at = datetime.fromisoformat(data.get('scheduled_at').replace('Z', '+00:00')) if data.get('scheduled_at') else None
        except ValueError:
            pass
            
    db.session.commit()
    
    return jsonify({"msg": "Content updated"}), 200

@content_route.route("/<int:content_id>", methods=["DELETE"])
@jwt_required()
def delete_content(content_id):
    user_id = get_jwt_identity()
    company_id = get_current_company_id(user_id)
    
    content = Content.query.filter_by(id=content_id, company_id=company_id).first()
    
    if not content:
        return jsonify({"msg": "Content not found"}), 404
        
    db.session.delete(content)
    db.session.commit()
    
    return jsonify({"msg": "Content deleted"}), 200

# --- Audio & Translation Generation ---
@content_route.route("/versions/<int:version_id>/audio", methods=["POST"])
@jwt_required()
def generate_audio(version_id):
    user_id = get_jwt_identity()
    data = request.get_json()
    voice_id = data.get("voice_id", "21m00Tcm4TlvDq8ikWAM") # Default Rachel
    
    # Check if version exists
    version = ContentVersion.query.get(version_id)
    if not version:
        return jsonify({"msg": "Version not found"}), 404

    # Create a default locale variant if not exists (assuming original is en-US)
    variant = LocaleVariant.query.filter_by(version_id=version_id, locale="en-US").first()
    if not variant:
        variant = LocaleVariant(version_id=version_id, locale="en-US", translated_script=version.script_text, status="approved")
        db.session.add(variant)
        db.session.commit()

    # Create AudioTrack entry
    track = AudioTrack(
        variant_id=variant.id,
        provider="elevenlabs",
        voice=voice_id,
        status="pending"
    )
    db.session.add(track)
    db.session.commit()

    # Call Orchestrator to generate audio
    orchestrator_url = os.getenv("A2A_ORCHESTRATOR_URL", "http://localhost:8001/orchestrate")
    payload = {
        "content": variant.translated_script,
        "task_type": "audio",
        "voice": voice_id,
        "audio": True
    }
    
    # Async call simulation or real call
    try:
        # In a real production app, this should be a background task (Celery/RQ)
        # Increased timeout to 120s to handle audio generation latency
        resp = requests.post(orchestrator_url, json=payload, timeout=120)
        if resp.status_code == 200:
            result = resp.json()
            
            if result.get("audio_base64"):
                # Save to file
                try:
                    audio_data = base64.b64decode(result.get("audio_base64"))
                    filename = f"audio_{version_id}_{uuid.uuid4().hex}.mp3"
                    
                    # Ensure directory exists
                    static_dir = os.path.join(os.getcwd(), "static", "audio")
                    os.makedirs(static_dir, exist_ok=True)
                    
                    filepath = os.path.join(static_dir, filename)
                    with open(filepath, "wb") as f:
                        f.write(audio_data)
                    
                    # Construct URL
                    # Assuming backend is running on localhost:5000
                    base_url = os.getenv("API_BASE_URL", "http://localhost:5000")
                    track.url = f"{base_url}/static/audio/{filename}"
                    track.status = "completed"
                    db.session.commit()
                    return jsonify({"msg": "Audio generation started", "track_id": track.id, "url": track.url}), 200
                except Exception as e:
                    track.status = "failed"
                    db.session.commit()
                    return jsonify({"msg": "Failed to save audio file", "error": str(e)}), 500
            
            # Fallback for mock URL if base64 is missing (legacy support)
            elif result.get("audio_url"):
                track.url = result.get("audio_url")
                track.status = "completed"
                db.session.commit()
                return jsonify({"msg": "Audio generation started", "track_id": track.id, "url": track.url}), 200
            else:
                track.status = "failed"
                error_msg = result.get("audio_error", "Unknown error from orchestrator")
                db.session.commit()
                return jsonify({"msg": "Audio generation failed", "error": error_msg}), 400
    except Exception as e:
        track.status = "failed"
        db.session.commit()
        return jsonify({"msg": "Failed to trigger audio generation", "error": str(e)}), 500

@content_route.route("/versions/<int:version_id>/translate", methods=["POST"])
@jwt_required()
def translate_version(version_id):
    data = request.get_json()
    target_locale = data.get("locale")
    
    version = ContentVersion.query.get(version_id)
    if not version:
        return jsonify({"msg": "Version not found"}), 404

    # Call Orchestrator
    orchestrator_url = os.getenv("A2A_ORCHESTRATOR_URL", "http://localhost:8001/orchestrate")
    payload = {
        "content": version.script_text,
        "task_type": "translate",
        "translation_locales": [target_locale],
        "audio": True # Request audio for translation
    }
    
    try:
        resp = requests.post(orchestrator_url, json=payload, timeout=120)
        if resp.status_code == 200:
            result = resp.json()
            
            # Get translation
            translations = result.get("translations", {})
            translated_text = translations.get(target_locale)
            
            if not translated_text or "Error" in translated_text:
                 return jsonify({"msg": "Translation failed", "error": translated_text}), 500

            variant = LocaleVariant(
                version_id=version_id,
                locale=target_locale,
                translated_script=translated_text,
                translation_source="ai",
                status="draft"
            )
            db.session.add(variant)
            db.session.commit()
            
            # Handle Audio for Translation
            audio_translations = result.get("audio_translations", {})
            audio_base64 = audio_translations.get(target_locale)
            
            if audio_base64:
                try:
                    audio_data = base64.b64decode(audio_base64)
                    filename = f"audio_{version_id}_{target_locale}_{uuid.uuid4().hex}.mp3"
                    
                    # Ensure directory exists
                    static_dir = os.path.join(os.getcwd(), "static", "audio")
                    os.makedirs(static_dir, exist_ok=True)
                    
                    filepath = os.path.join(static_dir, filename)
                    with open(filepath, "wb") as f:
                        f.write(audio_data)
                    
                    # Construct URL
                    base_url = os.getenv("API_BASE_URL", "http://localhost:5000")
                    audio_url = f"{base_url}/static/audio/{filename}"
                    
                    # Create AudioTrack
                    track = AudioTrack(
                        variant_id=variant.id,
                        provider="elevenlabs_or_gcp",
                        voice="default",
                        url=audio_url,
                        status="completed"
                    )
                    db.session.add(track)
                    db.session.commit()
                except Exception as e:
                    print(f"Failed to save translated audio: {e}")

            return jsonify({"msg": "Translation completed", "variant_id": variant.id, "text": translated_text}), 201
        else:
            return jsonify({"msg": "Translation failed", "error": f"Orchestrator error: {resp.status_code}"}), 500
    except Exception as e:
        return jsonify({"msg": "Translation failed", "error": str(e)}), 500
