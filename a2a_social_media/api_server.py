import os
import uvicorn
import uuid
import traceback
import requests
import base64
import json
import re
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google.cloud import texttospeech

# Load environment variables
load_dotenv()

# Set Google Application Credentials if file exists
if os.path.exists("credentials.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"

from pydantic import BaseModel
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part
from agent import root_agent

# --- ACTION REQUIRED: PASTE YOUR GOOGLE API KEY BELOW ---
# If you have it in your environment variables, this line checks that first.
os.environ["GOOGLE_API_KEY"] = "AIzaSyBGv0Q0TYaDaD8jpkZqg7yGForwtGx0zXI"
# --------------------------------------------------------
app = FastAPI(title="Content Orchestrator API")

# Initialize Runner with the app_name
APP_NAME = "content_orchestrator"
runner = InMemoryRunner(root_agent, app_name=APP_NAME)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ContentRequest(BaseModel):
    content: str
    task_type: str = "summarize"


class ContentResponse(BaseModel):
    status: str
    result: str
    agent_used: str = None


@app.get("/")
async def root():
    return {
        "message": "Content Orchestrator API",
        "endpoints": {
            "/process": "POST - Process content through the orchestrator",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/process", response_model=ContentResponse)
async def process_content(request: ContentRequest):
    """
    Process content through the orchestrator agent.
    """
    try:
        # Create the prompt
        prompt_text = f"""
Task type: {request.task_type}

Content to process:
{request.content}

Please delegate this to the appropriate agent and provide a complete response.
"""
        
        user_message = Content(
            role="user",
            parts=[Part(text=prompt_text)]
        )
        
        session_id = str(uuid.uuid4())
        
        # 1. Create session
        if hasattr(runner, "session_service"):
            await runner.session_service.create_session(
                session_id=session_id, 
                user_id="user",
                app_name=APP_NAME
            )

        # 2. Run agent and handle events safely
        result_text = ""
        
        async for event in runner.run_async(
            user_id="user",
            session_id=session_id,
            new_message=user_message
        ):
            # Check for standard message attribute
            if hasattr(event, 'message') and event.message:
                result_text = event.message
                
            # Check for complex content object
            elif hasattr(event, 'content'):
                # Handle List of parts
                if isinstance(event.content, list):
                    parts = []
                    for part in event.content:
                        if hasattr(part, 'text') and part.text is not None:
                            parts.append(part.text)
                        # Skip parts that are None (like function calls)
                    if parts:
                        result_text = ''.join(parts)
                        
                # Handle Object with .parts attribute
                elif hasattr(event.content, 'parts') and event.content.parts:
                    parts = []
                    for part in event.content.parts:
                        # --- CRITICAL FIX: Check if text is not None ---
                        if hasattr(part, 'text') and part.text is not None:
                            parts.append(part.text)
                        # -----------------------------------------------
                    if parts:
                        result_text = ''.join(parts)
                else:
                    # Fallback for simple string content
                    if hasattr(event.content, 'text') and event.content.text:
                         result_text = event.content.text
                    else:
                         content_str = str(event.content)
                         if not content_str.startswith("parts=") and not "role='model'" in content_str:
                             result_text = content_str
                    
            # Check for direct text attribute
            elif hasattr(event, 'text') and event.text:
                result_text = event.text
        
        if not result_text:
            result_text = "No text response generated (The agent might have performed an action but returned no text)."
        
        return ContentResponse(
            status="success",
            result=result_text,
            agent_used="content_orchestrator"
        )
    
    except Exception as e:
        error_detail = f"Error processing content: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing content: {str(e)}"
        )

class ChatRequest(BaseModel):
    session_id: str = None
    message: str

class ChatResponse(BaseModel):
    session_id: str
    response: str

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Interactive chat with the agent.
    """
    try:
        session_id = request.session_id or str(uuid.uuid4())
        
        # Ensure session exists
        if hasattr(runner, "session_service"):
            try:
                # Try to create the session. If it exists, this might fail or overwrite depending on implementation.
                # For InMemoryRunner, we need to ensure it exists before running.
                await runner.session_service.create_session(
                    session_id=session_id, 
                    user_id="user",
                    app_name=APP_NAME
                )
            except Exception as e:
                # If session already exists, we might get an error. 
                # We log it but proceed, assuming the session is available for run_async.
                print(f"Session management info: {e}")

        user_message = Content(
            role="user",
            parts=[Part(text=request.message)]
        )
        
        result_text = ""
        async for event in runner.run_async(
            user_id="user",
            session_id=session_id,
            new_message=user_message
        ):
            if hasattr(event, 'message') and event.message:
                result_text = event.message
            elif hasattr(event, 'content'):
                if isinstance(event.content, list):
                    parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                    if parts:
                        result_text = ''.join(parts)
                elif hasattr(event.content, 'parts'):
                    parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                    if parts:
                        result_text = ''.join(parts)
                else:
                    result_text = str(event.content)
            elif hasattr(event, 'text') and event.text:
                result_text = event.text
        
        return ChatResponse(
            session_id=session_id,
            response=result_text
        )
    except Exception as e:
        print(f"Chat error: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

# --- Advanced Orchestration Endpoint for GCP/Gemini/ADK/A2A/ElevenLabs ---
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator

class OrchestrateRequest(BaseModel):
    session_id: str = None
    content: str
    task_type: str = "script"
    audio: bool = False
    translation_locales: list = []
    caption: bool = False
    voice: str = None
    # Add more fields as needed

@app.post("/orchestrate")
async def orchestrate(request: OrchestrateRequest):
    """
    Orchestrate advanced content creation: script, audio, translation, captions.
    """
    try:
        result_text = ""
        session_id = request.session_id or str(uuid.uuid4())
        
        # 1. Script Generation (Gemini/ADK) - Only if NOT audio/translate only task
        if request.task_type not in ["audio", "translate"]:
            prompt_text = f"""
Task type: {request.task_type}\n\nContent to process:\n{request.content}\n\nPlease generate a script and, if requested, audio, translations, and captions.\n"""
            user_message = Content(role="user", parts=[Part(text=prompt_text)])
            
            if hasattr(runner, "session_service"):
                await runner.session_service.create_session(
                    session_id=session_id, 
                    user_id="user",
                    app_name=APP_NAME
                )
            # 2. Run agent for script
            async for event in runner.run_async(
                user_id="user",
                session_id=session_id,
                new_message=user_message
            ):
                if hasattr(event, 'message') and event.message:
                    result_text = event.message
                elif hasattr(event, 'content'):
                    if isinstance(event.content, list):
                        parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                        if parts:
                            result_text = ''.join(parts)
                    elif hasattr(event.content, 'parts'):
                        parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                        if parts:
                            result_text = ''.join(parts)
                    else:
                        result_text = str(event.content)
                elif hasattr(event, 'text') and event.text:
                    result_text = event.text
        else:
            # For audio/translate tasks, the input content IS the script
            result_text = request.content

        # 3. Optionally: Audio Generation (ElevenLabs)
        audio_url = None
        audio_base64 = None
        audio_error = None
        
        # Extract voiceover script if available
        text_to_speak = result_text
        
        # Try to parse JSON if it looks like JSON
        try:
            if result_text.strip().startswith("{") and result_text.strip().endswith("}"):
                json_data = json.loads(result_text)
                if "content" in json_data:
                    text_to_speak = json_data["content"]
                    print("Extracted content from JSON for audio generation.")
        except Exception as e:
            print(f"JSON parsing failed: {e}")

        # If it's a full script generation (and not JSON), try to extract voiceover using the new agent
        if request.audio and request.task_type != "audio" and text_to_speak == result_text:
             try:
                print("Extracting voiceover text using AI agent...")
                extraction_prompt = f"Please extract ONLY the spoken voiceover text from the following script. Remove headers, hashtags, and visual cues:\n\n{result_text}"
                extraction_message = Content(role="user", parts=[Part(text=extraction_prompt)])
                
                extracted_text = ""
                # Use a new session for extraction to avoid context pollution or just append to current
                # Appending to current is better for context
                # Ensure session exists if we skipped script generation
                if request.task_type in ["audio", "translate"]:
                     if hasattr(runner, "session_service"):
                        try:
                            await runner.session_service.create_session(
                                session_id=session_id, 
                                user_id="user",
                                app_name=APP_NAME
                            )
                        except:
                            pass # Session might exist

                async for event in runner.run_async(
                    user_id="user",
                    session_id=session_id,
                    new_message=extraction_message
                ):
                    if hasattr(event, 'message') and event.message:
                        extracted_text = event.message
                    elif hasattr(event, 'content'):
                        if isinstance(event.content, list):
                            parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                            if parts:
                                extracted_text = ''.join(parts)
                        elif hasattr(event.content, 'parts'):
                            parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                            if parts:
                                extracted_text = ''.join(parts)
                        else:
                            extracted_text = str(event.content)
                    elif hasattr(event, 'text') and event.text:
                        extracted_text = event.text
                
                if extracted_text and len(extracted_text) > 10:
                    text_to_speak = extracted_text
                    print("Voiceover extracted successfully.")
             except Exception as e:
                print(f"Voiceover extraction failed, falling back to full text: {e}")

        # If task_type is 'audio', we assume the input IS the script to be spoken (manual override)
        if request.task_type == "audio":
             text_to_speak = request.content
             print(f"Audio Task Input (first 100 chars): {request.content[:100]}...")
             
             # Check if the input content is actually a JSON string (e.g. from the Studio editor)
             json_parsed = False
             try:
                # Use regex to find the first JSON object
                json_match = re.search(r'\{.*\}', request.content, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                    json_data = json.loads(json_str)
                    if "content" in json_data:
                        text_to_speak = json_data["content"]
                        print("Extracted content from JSON input for audio task.")
                        json_parsed = True
                    elif "body" in json_data:
                        text_to_speak = json_data["body"]
                        print("Extracted body from JSON input for audio task.")
                        json_parsed = True
                    else:
                        print("JSON found but no 'content' or 'body' field.")
                else:
                    print("No JSON object found in input.")
             except Exception as e:
                print(f"JSON parsing for audio task failed: {e}")
             
             # Fallback: If JSON parsing failed OR if the text still looks like a full script
             # We check for common headers or if it wasn't parsed as JSON
             needs_cleaning = not json_parsed or "Hook:" in text_to_speak or "Visual:" in text_to_speak or "{" in text_to_speak or "Headline:" in text_to_speak
             
             if needs_cleaning:
                 try:
                    print("Input needs cleaning. Using voiceover_extractor_agent...")
                    extraction_prompt = f"Extract ONLY the spoken voiceover text from this:\n\n{text_to_speak}"
                    extraction_message = Content(role="user", parts=[Part(text=extraction_prompt)])
                    
                    extract_session_id = str(uuid.uuid4())
                    if hasattr(runner, "session_service"):
                        await runner.session_service.create_session(
                            session_id=extract_session_id, 
                            user_id="user",
                            app_name=APP_NAME
                        )

                    extracted_text = ""
                    async for event in runner.run_async(
                        user_id="user",
                        session_id=extract_session_id,
                        new_message=extraction_message
                    ):
                        if hasattr(event, 'message') and event.message:
                            extracted_text = event.message
                        elif hasattr(event, 'content'):
                            if isinstance(event.content, list):
                                parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                                if parts:
                                    extracted_text = ''.join(parts)
                            elif hasattr(event.content, 'parts') and event.content.parts:
                                parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                                if parts:
                                    extracted_text = ''.join(parts)
                            else:
                                # Fallback: try to extract text from content if it's not a list or parts
                                # Avoid str(event.content) if it's a complex object
                                if hasattr(event.content, 'text') and event.content.text:
                                     extracted_text = event.content.text
                                else:
                                     # Only use str() if it looks like a primitive
                                     content_str = str(event.content)
                                     if not content_str.startswith("parts=") and not "role='model'" in content_str:
                                         extracted_text = content_str
                        elif hasattr(event, 'text') and event.text:
                            extracted_text = event.text
                    
                    if extracted_text and len(extracted_text) > 5:
                        text_to_speak = extracted_text
                        print("Voiceover extracted via agent.")
                 except Exception as e:
                     print(f"Agent extraction failed: {e}")
        
        # Helper function for audio generation
        def generate_audio_safe(text, voice_id=None, locale="en-US"):
            try:
                # Try ElevenLabs first
                v_id = voice_id or request.voice or "21m00Tcm4TlvDq8ikWAM"
                elevenlabs_api = f"https://api.elevenlabs.io/v1/text-to-speech/{v_id}"
                elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
                
                if elevenlabs_key:
                    headers = {"xi-api-key": elevenlabs_key, "Content-Type": "application/json"}
                    payload = {
                        "text": text,
                        "model_id": "eleven_multilingual_v2",
                        "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}
                    }
                    print(f"Generating audio with ElevenLabs for voice {v_id}...")
                    resp = requests.post(elevenlabs_api, json=payload, headers=headers, timeout=60)
                    if resp.status_code == 200:
                        return base64.b64encode(resp.content).decode('utf-8'), None
                    print(f"ElevenLabs Error: {resp.status_code} - {resp.text}")
                
                # Fallback to Google Cloud TTS
                print("Trying Google Cloud TTS...")
                client = texttospeech.TextToSpeechClient()
                synthesis_input = texttospeech.SynthesisInput(text=text)
                voice_params = texttospeech.VoiceSelectionParams(
                    language_code=locale, ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                )
                audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
                response = client.synthesize_speech(input=synthesis_input, voice=voice_params, audio_config=audio_config)
                return base64.b64encode(response.audio_content).decode('utf-8'), None
            except Exception as e:
                return None, str(e)

        if request.audio and text_to_speak:
            audio_base64, audio_error = generate_audio_safe(text_to_speak)

        # 4. Optionally: Translation (Gemini/ADK)
        translations = {}
        audio_translations = {}
        if request.translation_locales:
            # Determine what to translate: prefer the spoken content if available, otherwise full text
            source_text = text_to_speak if text_to_speak and len(text_to_speak) < len(result_text) else result_text
            
            for locale in request.translation_locales:
                try:
                    prompt = f"Translate the following script to {locale}:\n{source_text}"
                    user_message = Content(role="user", parts=[Part(text=prompt)])
                    trans_text = ""
                    
                    trans_session_id = str(uuid.uuid4())
                    if hasattr(runner, "session_service"):
                        await runner.session_service.create_session(
                            session_id=trans_session_id, 
                            user_id="user",
                            app_name=APP_NAME
                        )

                    async for event in runner.run_async(
                        user_id="user",
                        session_id=trans_session_id,
                        new_message=user_message
                    ):
                        chunk_text = ""
                        if hasattr(event, 'message') and event.message:
                            chunk_text = event.message
                        elif hasattr(event, 'content'):
                            if isinstance(event.content, list):
                                parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                                if parts:
                                    chunk_text = ''.join(parts)
                            elif hasattr(event.content, 'parts') and event.content.parts:
                                parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                                if parts:
                                    chunk_text = ''.join(parts)
                            else:
                                # Fallback: try to extract text from content if it's not a list or parts
                                if hasattr(event.content, 'text') and event.content.text:
                                     chunk_text = event.content.text
                                else:
                                     content_str = str(event.content)
                                     if not content_str.startswith("parts=") and "role='model'" not in content_str:
                                         chunk_text = content_str
                        elif hasattr(event, 'text') and event.text:
                            chunk_text = event.text
                        
                        if chunk_text:
                            trans_text += chunk_text
                    

                    translations[locale] = trans_text
                    
                    # Generate audio for translation if requested
                    if request.audio:
                        trans_audio, trans_error = generate_audio_safe(trans_text, locale=locale)
                        if trans_audio:
                            audio_translations[locale] = trans_audio
                        else:
                            audio_translations[locale] = f"Error: {trans_error}"

                except Exception as e:
                    translations[locale] = f"Error: {e}"
        
        # 5. Multi-lingual Audio Generation (if translations exist)
        # Handled above in the loop
        
        # 6. Optionally: Caption Generation (Gemini/ADK)
        captions = None
        if request.caption and result_text:
            try:
                prompt = f"Generate SRT captions for the following script:\n{result_text}"
                user_message = Content(role="user", parts=[Part(text=prompt)])
                cap_text = ""
                
                cap_session_id = str(uuid.uuid4())
                if hasattr(runner, "session_service"):
                    await runner.session_service.create_session(
                        session_id=cap_session_id, 
                        user_id="user",
                        app_name=APP_NAME
                    )

                async for event in runner.run_async(
                    user_id="user",
                    session_id=cap_session_id,
                    new_message=user_message
                ):
                    if hasattr(event, 'message') and event.message:
                        cap_text = event.message
                    elif hasattr(event, 'content'):
                        if isinstance(event.content, list):
                            parts = [part.text for part in event.content if hasattr(part, 'text') and part.text]
                            if parts:
                                cap_text = ''.join(parts)
                        elif hasattr(event.content, 'parts'):
                            parts = [part.text for part in event.content.parts if hasattr(part, 'text') and part.text]
                            if parts:
                                cap_text = ''.join(parts)
                        else:
                            cap_text = str(event.content)
                    elif hasattr(event, 'text') and event.text:
                        cap_text = event.text
                captions = cap_text
            except Exception as e:
                captions = f"Error: {e}"
        # 6. Return all artifacts
        return {
            "script": result_text,
            "audio_url": audio_url,
            "audio_base64": audio_base64,
            "audio_error": audio_error,
            "translations": translations,
            "audio_translations": audio_translations,
            "captions": captions
        }
    except Exception as e:
        print(f"Orchestration error: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Orchestration error: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)