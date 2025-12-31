import os
import requests
from models import db, AudioTrack, LocaleVariant
from dotenv import load_dotenv

load_dotenv()

# This is a simple background job for audio generation (to be run with a scheduler or Celery/RQ)
def generate_audio_for_variant(variant_id, script_text, voice="Rachel"):
    elevenlabs_api = os.getenv("ELEVENLABS_API_URL", "https://api.elevenlabs.io/v1/text-to-speech")
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
    headers = {"xi-api-key": elevenlabs_key, "Content-Type": "application/json"}
    payload = {"text": script_text, "voice": voice}
    resp = requests.post(elevenlabs_api, json=payload, headers=headers, timeout=60)
    audio_url = None
    if resp.status_code == 200:
        audio_url = resp.json().get("audio_url")
    track = AudioTrack(
        variant_id=variant_id,
        provider="elevenlabs",
        voice=voice,
        url=audio_url,
        status="ready" if audio_url else "error"
    )
    db.session.add(track)
    db.session.commit()
    return audio_url

# Example usage (to be called from a task queue or Flask CLI):
# generate_audio_for_variant(variant_id=1, script_text="Hello world", voice="Rachel")
