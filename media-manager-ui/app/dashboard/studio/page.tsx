"use client";

import React, { useState, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { API_URL } from '@/lib/config';
import { 
  Play, 
  Pause, 
  Globe, 
  Mic, 
  FileText, 
  Save, 
  Loader2, 
  Languages,
  Headphones,
  Download,
  Share2,
  Settings,
  Wand2,
  Upload,
  Youtube
} from "lucide-react";

// --- API Client ---
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    "Content-Type": "application/json",
    "Authorization": `Bearer ${token}`
  };
};

const api = {
  getVersions: async (contentId: string) => {
    const token = localStorage.getItem('token');
    const res = await fetch(`${API_URL}/content/${contentId}/versions`, {
      headers: { 
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}` 
      }
    });
    return res.json();
  },
  getVersion: async (contentId: string, versionId: string) => {
    const token = localStorage.getItem('token');
    const res = await fetch(`${API_URL}/content/${contentId}/versions/${versionId}`, {
      headers: { 
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}` 
      }
    });
    return res.json();
  },
  generateAudio: async (versionId: string, voiceId: string) => {
    const res = await fetch(`${API_URL}/content/versions/${versionId}/audio`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ voice_id: voiceId }),
    });
    return res.json();
  },
  translate: async (versionId: string, locale: string) => {
    const res = await fetch(`${API_URL}/content/versions/${versionId}/translate`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ locale }),
    });
    return res.json();
  }
};

import { useSpeechRecognition } from "@/hooks/useSpeechRecognition";

export default function ContentStudioPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const contentId = searchParams.get("content_id");
  const versionId = searchParams.get("version_id");

  const [loading, setLoading] = useState(true);
  const [version, setVersion] = useState<any>(null);
  const [activeTab, setActiveTab] = useState("script");
  const [processing, setProcessing] = useState(false);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [scriptText, setScriptText] = useState("");

  const { isListening, transcript, startListening } = useSpeechRecognition();

  useEffect(() => {
    if (transcript) {
      setScriptText((prev) => prev + (prev ? " " : "") + transcript);
    }
  }, [transcript]);

  useEffect(() => {
    if (contentId) {
      if (versionId) {
        loadVersion(versionId);
      } else {
        // Fetch latest version if versionId is missing
        fetchLatestVersion();
      }
    } else {
      setLoading(false);
    }
  }, [contentId, versionId]);

  const fetchLatestVersion = async () => {
    try {
      const versions = await api.getVersions(contentId!);
      if (versions && versions.length > 0) {
        // Redirect to the latest version
        router.replace(`/dashboard/studio?content_id=${contentId}&version_id=${versions[0].id}`);
      } else {
        // No versions found, maybe create one or show empty state
        setLoading(false);
      }
    } catch (e) {
      console.error(e);
      setLoading(false);
    }
  };

  const loadVersion = async (vId: string) => {
    try {
      const data = await api.getVersion(contentId!, vId);
      
      if (data.msg === "Token has expired" || data.msg === "Missing Authorization Header") {
         router.push('/login');
         return;
      }

      if (data && data.id) {
        setVersion(data);
        setScriptText(data.script_text || "");
        // Check if audio exists in variants
        const audioVariant = data.locales?.find((l: any) => l.locale === "en-US"); // Assuming en-US for now
        // In a real app, we'd check the AudioTrack relation, but for now let's assume if we have a URL in state it's fresh
      } else {
        console.error("Invalid version data", data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateAudio = async () => {
    setProcessing(true);
    try {
      const res = await api.generateAudio(versionId!, "21m00Tcm4TlvDq8ikWAM"); // Default voice
      if (res.url) {
        setAudioUrl(res.url);
      } else if (res.error) {
        alert(`Audio generation failed: ${res.error}`);
      } else {
        alert("Audio generation started! Check back in a moment.");
      }
    } catch (e) {
      console.error(e);
      alert("Failed to start audio generation");
    } finally {
      setProcessing(false);
    }
  };

  const handleTranslate = async (locale: string) => {
    setProcessing(true);
    try {
      const res = await api.translate(versionId!, locale);
      if (res.msg === "Translation completed") {
        await loadVersion(versionId!); // Reload to see new translation
      } else {
        alert(`Translation failed: ${res.error || res.msg}`);
      }
    } catch (e) {
      console.error(e);
      alert("Translation failed");
    } finally {
      setProcessing(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="flex flex-col items-center">
          <Loader2 className="animate-spin text-blue-600 mb-4" size={48} />
          <p className="text-gray-500 font-medium">Loading Studio...</p>
        </div>
      </div>
    );
  }

  if (!version) {
    return <div className="p-8 text-center text-gray-500">Version not found.</div>;
  }

  return (
    <div className="h-[calc(100vh-64px)] flex flex-col bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center shadow-sm z-10">
        <div className="flex items-center gap-4">
          <div className="w-10 h-10 bg-blue-100 text-blue-600 rounded-lg flex items-center justify-center">
            <Wand2 size={20} />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900">Content Studio</h1>
            <div className="flex items-center gap-2 text-xs text-gray-500">
              <span className="bg-gray-100 px-2 py-0.5 rounded">v{version.id}</span>
              <span>•</span>
              <span>Last edited just now</span>
            </div>
          </div>
        </div>
        <div className="flex gap-3">
          <button className="px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 flex items-center gap-2 font-medium transition-colors">
            <Save size={18} /> Save Draft
          </button>
          {/* YouTube button removed */}
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <div className="w-72 bg-white border-r border-gray-200 flex flex-col">
          <div className="p-4 space-y-1">
            <button 
              onClick={() => setActiveTab("script")}
              className={`w-full text-left px-4 py-3 rounded-xl flex items-center gap-3 transition-all ${activeTab === "script" ? "bg-blue-50 text-blue-700 font-semibold" : "text-gray-600 hover:bg-gray-50"}`}
            >
              <FileText size={20} /> Script Editor
            </button>
            <button 
              onClick={() => setActiveTab("audio")}
              className={`w-full text-left px-4 py-3 rounded-xl flex items-center gap-3 transition-all ${activeTab === "audio" ? "bg-purple-50 text-purple-700 font-semibold" : "text-gray-600 hover:bg-gray-50"}`}
            >
              <Mic size={20} /> Audio & Voiceover
            </button>
            <button 
              onClick={() => setActiveTab("translations")}
              className={`w-full text-left px-4 py-3 rounded-xl flex items-center gap-3 transition-all ${activeTab === "translations" ? "bg-green-50 text-green-700 font-semibold" : "text-gray-600 hover:bg-gray-50"}`}
            >
              <Globe size={20} /> Localization
            </button>
            <button 
              onClick={() => setActiveTab("publish")}
              className={`w-full text-left px-4 py-3 rounded-xl flex items-center gap-3 transition-all ${activeTab === "publish" ? "bg-orange-50 text-orange-700 font-semibold" : "text-gray-600 hover:bg-gray-50"}`}
            >
              <Share2 size={20} /> Publish
            </button>
          </div>
          
          <div className="mt-auto p-4 border-t border-gray-100">
            <div className="bg-gray-50 rounded-xl p-4">
              <h4 className="text-xs font-semibold text-gray-500 uppercase mb-2">Project Stats</h4>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-600">Words</span>
                <span className="font-medium">{version.script_text?.split(' ').length || 0}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Est. Duration</span>
                <span className="font-medium">~{Math.ceil((version.script_text?.split(' ').length || 0) / 150)} min</span>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto p-8">
          
          {activeTab === "script" && (
            <div className="max-w-4xl mx-auto animate-in fade-in duration-300">
              {/* Structured Data Display */}
              {version.metadata && version.metadata.hook && (
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                    <h3 className="text-xs font-bold text-gray-500 uppercase mb-2">Hook</h3>
                    <p className="text-gray-900 font-medium">{version.metadata.hook}</p>
                  </div>
                  <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm">
                    <h3 className="text-xs font-bold text-gray-500 uppercase mb-2">Call to Action</h3>
                    <p className="text-gray-900 font-medium">{version.metadata.cta || "N/A"}</p>
                  </div>
                  <div className="bg-white p-4 rounded-xl border border-gray-200 shadow-sm col-span-2">
                    <h3 className="text-xs font-bold text-gray-500 uppercase mb-2">Visual Suggestions</h3>
                    <p className="text-gray-600 text-sm">{version.metadata.visual || "N/A"}</p>
                  </div>
                </div>
              )}

              <div className="bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden">
                <div className="border-b border-gray-200 px-6 py-4 flex justify-between items-center bg-gray-50/50">
                  <h2 className="font-semibold text-gray-800">Script Body</h2>
                  <div className="flex items-center gap-2">
                    <button 
                      onClick={startListening}
                      className={`p-2 rounded-lg transition-colors ${isListening ? "bg-red-100 text-red-600 animate-pulse" : "hover:bg-gray-200 text-gray-500"}`}
                      title="Dictate Script"
                    >
                      <Mic size={16} />
                    </button>
                    <span className={`text-xs px-2 py-1 rounded-full font-medium ${version.ai_generated ? "bg-purple-100 text-purple-700" : "bg-gray-100 text-gray-700"}`}>
                      {version.ai_generated ? "✨ AI Generated" : "Manual Draft"}
                    </span>
                    <button className="p-2 hover:bg-gray-200 rounded-lg text-gray-500 transition-colors">
                      <Settings size={16} />
                    </button>
                  </div>
                </div>
                <textarea 
                  className="w-full h-[600px] p-8 focus:outline-none font-mono text-base leading-relaxed resize-none text-gray-800"
                  value={scriptText}
                  onChange={(e) => setScriptText(e.target.value)}
                  placeholder="Start writing your script here..."
                />
              </div>
              
              {version.metadata && version.metadata.hashtags && (
                 <div className="mt-4">
                    <h3 className="text-xs font-bold text-gray-500 uppercase mb-2">Hashtags</h3>
                    <div className="flex flex-wrap gap-2">
                      {version.metadata.hashtags.split(' ').map((tag: string, i: number) => (
                        <span key={i} className="bg-blue-50 text-blue-600 px-3 py-1 rounded-full text-sm font-medium">
                          {tag}
                        </span>
                      ))}
                    </div>
                 </div>
              )}
            </div>
          )}

          {activeTab === "audio" && (
            <div className="max-w-4xl mx-auto animate-in fade-in duration-300">
              <div className="flex justify-between items-end mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Audio Production</h2>
                  <p className="text-gray-500 mt-1">Generate lifelike voiceovers using ElevenLabs</p>
                </div>
              </div>
              
              <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm mb-8">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-indigo-600 rounded-full flex items-center justify-center text-white shadow-md">
                      <Headphones size={24} />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900 text-lg">English (Original)</h3>
                      <div className="flex items-center gap-2 mt-1">
                        <span className="text-sm text-gray-500">Voice:</span>
                        <select className="text-sm font-medium bg-gray-100 border-none rounded px-2 py-0.5 focus:ring-0 cursor-pointer">
                          <option>Rachel (American, Calm)</option>
                          <option>Adam (American, Deep)</option>
                          <option>Eleven (Multilingual)</option>
                        </select>
                      </div>
                    </div>
                  </div>
                  <button 
                    onClick={handleGenerateAudio}
                    disabled={processing}
                    className="px-6 py-3 bg-purple-600 text-white rounded-xl hover:bg-purple-700 disabled:opacity-50 flex items-center gap-2 font-medium shadow-md hover:shadow-lg transition-all"
                  >
                    {processing ? <Loader2 className="animate-spin" size={20} /> : <Play size={20} />}
                    Generate Audio
                  </button>
                </div>
                
                {/* Audio Player */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-200 mb-6">
                  {audioUrl ? (
                    <audio controls className="w-full h-10">
                      <source src={audioUrl} type="audio/mpeg" />
                      Your browser does not support the audio element.
                    </audio>
                  ) : (
                    <div className="h-16 flex items-center justify-center text-gray-400 text-sm border-2 border-dashed border-gray-200 rounded-lg">
                      No audio generated yet. Click the button above to start.
                    </div>
                  )}
                </div>

                {/* Video Upload Section */}
                <div className="border-t border-gray-200 pt-6">
                  <h3 className="font-bold text-gray-900 text-lg mb-4">Video Integration</h3>
                  <div className="flex gap-4 items-center">
                    <div className="flex-1 border-2 border-dashed border-gray-300 rounded-xl p-8 flex flex-col items-center justify-center text-gray-500 hover:bg-gray-50 transition-colors cursor-pointer">
                      <Upload size={32} className="mb-2 text-gray-400" />
                      <span className="text-sm font-medium">Upload Video File</span>
                      <span className="text-xs text-gray-400 mt-1">MP4, MOV up to 50MB</span>
                    </div>
                    <div className="w-12 h-12 flex items-center justify-center text-gray-300">
                      <span className="text-2xl">+</span>
                    </div>
                    <div className="flex-1 bg-gray-100 rounded-xl p-8 flex flex-col items-center justify-center text-gray-400">
                      <Headphones size={32} className="mb-2" />
                      <span className="text-sm font-medium">Generated Audio</span>
                    </div>
                  </div>
                  <div className="mt-4 flex justify-end">
                     <button className="px-6 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 disabled:opacity-50 text-sm font-medium">
                        Combine & Preview
                     </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "translations" && (
            <div className="max-w-4xl mx-auto animate-in fade-in duration-300">
              <div className="flex justify-between items-center mb-8">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Localization</h2>
                  <p className="text-gray-500 mt-1">Translate your content for global audiences</p>
                </div>
                <div className="flex gap-2">
                  <button 
                    onClick={() => handleTranslate("es-ES")}
                    disabled={processing}
                    className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors flex items-center gap-2"
                  >
                    <span className="text-lg">🇪🇸</span> Spanish
                  </button>
                  <button 
                    onClick={() => handleTranslate("fr-FR")}
                    disabled={processing}
                    className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors flex items-center gap-2"
                  >
                    <span className="text-lg">🇫🇷</span> French
                  </button>
                  <button 
                    onClick={() => handleTranslate("de-DE")}
                    disabled={processing}
                    className="px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors flex items-center gap-2"
                  >
                    <span className="text-lg">🇩🇪</span> German
                  </button>
                </div>
              </div>

              <div className="grid gap-6">
                {version.locales && version.locales.map((locale: any) => (
                  <div key={locale.id} className="bg-white border border-gray-200 rounded-2xl overflow-hidden shadow-sm hover:shadow-md transition-shadow">
                    <div className="bg-gray-50 px-6 py-4 border-b border-gray-200 flex justify-between items-center">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-white rounded-full border border-gray-200 flex items-center justify-center">
                          <Languages size={16} className="text-gray-500" />
                        </div>
                        <span className="font-bold text-gray-900">{locale.locale}</span>
                      </div>
                      <div className="flex items-center gap-3">
                        <span className={`text-xs px-2.5 py-1 rounded-full font-medium uppercase tracking-wide ${
                          locale.status === 'approved' ? 'bg-green-100 text-green-700' : 'bg-blue-100 text-blue-700'
                        }`}>
                          {locale.status}
                        </span>
                        <button className="text-gray-400 hover:text-gray-600">
                          <Download size={18} />
                        </button>
                      </div>
                    </div>
                    <div className="p-6">
                      <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed font-mono bg-gray-50 p-4 rounded-xl border border-gray-100 mb-4">
                        {locale.translated_script}
                      </p>
                      
                      {locale.audio_tracks && locale.audio_tracks.length > 0 && (
                        <div className="bg-gray-100 rounded-lg p-3 flex items-center gap-3">
                          <div className="w-8 h-8 bg-purple-100 text-purple-600 rounded-full flex items-center justify-center">
                            <Headphones size={16} />
                          </div>
                          <div className="flex-1">
                            <p className="text-xs font-medium text-gray-900">Dubbed Audio</p>
                            <audio controls className="w-full h-6 mt-1">
                              <source src={locale.audio_tracks[0].url} type="audio/mpeg" />
                              Your browser does not support the audio element.
                            </audio>
                          </div>
                          <a href={locale.audio_tracks[0].url} download className="text-gray-400 hover:text-gray-600">
                            <Download size={16} />
                          </a>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                
                {(!version.locales || version.locales.length === 0) && (
                  <div className="text-center py-16 bg-white rounded-2xl border-2 border-dashed border-gray-200">
                    <div className="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mx-auto mb-4 text-gray-400">
                      <Globe size={32} />
                    </div>
                    <h3 className="text-lg font-medium text-gray-900">No translations yet</h3>
                    <p className="text-gray-500 mt-1">Select a language above to generate your first translation.</p>
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === "publish" && (
            <div className="max-w-4xl mx-auto animate-in fade-in duration-300">
              <div className="mb-8">
                <h2 className="text-2xl font-bold text-gray-900">Publishing</h2>
                <p className="text-gray-500 mt-1">Distribute your content across platforms</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* YouTube */}
                <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex items-center gap-4 mb-4">
                    <div className="w-12 h-12 bg-red-100 text-red-600 rounded-full flex items-center justify-center">
                      <Youtube size={24} />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900">YouTube</h3>
                      <p className="text-sm text-gray-500">Connect account</p>
                    </div>
                  </div>
                  <button className="w-full py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 font-medium text-sm">
                    Connect & Post
                  </button>
                </div>

                {/* LinkedIn */}
                <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex items-center gap-4 mb-4">
                    <div className="w-12 h-12 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center">
                      <Share2 size={24} />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900">LinkedIn</h3>
                      <p className="text-sm text-gray-500">Connect account</p>
                    </div>
                  </div>
                  <button className="w-full py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 font-medium text-sm">
                    Connect & Post
                  </button>
                </div>

                {/* Twitter/X */}
                <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex items-center gap-4 mb-4">
                    <div className="w-12 h-12 bg-gray-100 text-gray-900 rounded-full flex items-center justify-center">
                      <span className="text-xl font-bold">X</span>
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900">Twitter / X</h3>
                      <p className="text-sm text-gray-500">Connect account</p>
                    </div>
                  </div>
                  <button className="w-full py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 font-medium text-sm">
                    Connect & Post
                  </button>
                </div>

                {/* Instagram */}
                <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
                  <div className="flex items-center gap-4 mb-4">
                    <div className="w-12 h-12 bg-pink-100 text-pink-600 rounded-full flex items-center justify-center">
                      <Share2 size={24} />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900">Instagram</h3>
                      <p className="text-sm text-gray-500">Connect account</p>
                    </div>
                  </div>
                  <button className="w-full py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 font-medium text-sm">
                    Connect & Post
                  </button>
                </div>
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
