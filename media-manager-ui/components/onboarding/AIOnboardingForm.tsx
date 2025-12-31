'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { API_URL } from '@/lib/config';

const questions = [
  { key: 'goal', label: 'What is your primary goal with this topic?' },
  { key: 'audience_language', label: 'What is the content and audience language?' },
  { key: 'demography', label: 'What is the user demography?' },
  { key: 'trust_factor', label: 'Why should they trust you on this topic?' },
  { key: 'problem_solved', label: 'What problem, question, or gap will your content solve for them?' },
  { key: 'target_audience', label: 'Who do you want to reach?' },
  { key: 'content_goal', label: 'What is your primary goal with this content?' },
  { key: 'value_proposition', label: 'What value will people consistently gain by following you?' },
  { key: 'success_metrics', label: 'What would success look like in 3–6 months?' },
  { key: 'content_topics', label: 'What is your content about?' },
  { key: 'publish_channels', label: 'Where do you plan to publish most actively?' },
  { key: 'frequency', label: 'How often can you realistically create content?' },
];

const ORCHESTRATOR_API_URL = 'http://localhost:8001';

export default function AIOnboardingForm() {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [summary, setSummary] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [trainingAI, setTrainingAI] = useState(false);
  const router = useRouter();

  const handleChange = (key: string, value: string) => {
    setAnswers(prev => ({ ...prev, [key]: value }));
  };

  const handleTrainAI = async () => {
    // Concatenate all answers into a single content string
    const concatenatedContent = questions
      .map(q => `${q.label}\n${answers[q.key] || ''}`)
      .join('\n\n');

    if (!concatenatedContent.trim()) {
      alert('Please fill in the form before training AI');
      return;
    }

    setTrainingAI(true);

    try {
      const res = await fetch(`${ORCHESTRATOR_API_URL}/process`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content: concatenatedContent,
          task_type: 'summarize'
        }),
      });

      if (!res.ok) {
        throw new Error('Failed to process content');
      }

      const data = await res.json();
      setSummary(data.result);
    } catch (err) {
      console.error(err);
      alert('Error training AI. Make sure the orchestrator API is running at http://localhost:8001');
    } finally {
      setTrainingAI(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    const token = localStorage.getItem('token');

    try {
      const res = await fetch(`${API_URL}/company/onboarding`, {
        method: 'POST',
        headers: { 
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          ...answers,
          summary: summary
        }),
      });

      if (!res.ok) {
        throw new Error('Failed to submit onboarding');
      }

      router.push('/dashboard');
    } catch (err) {
      console.error(err);
      alert('Error submitting form');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto bg-white p-8 rounded shadow-md">
      <h1 className="text-2xl font-bold mb-6 text-center text-black">AI Onboarding</h1>
      <form onSubmit={handleSubmit}>
        {questions.map((q) => (
          <div key={q.key} className="mb-6">
            <label className="block text-gray-700 text-sm font-bold mb-2">{q.label}</label>
            <textarea
              className="w-full p-2 border rounded text-black"
              rows={3}
              value={answers[q.key] || ''}
              onChange={(e) => handleChange(q.key, e.target.value)}
              required
            />
          </div>
        ))}
        
        <button
          type="button"
          onClick={handleTrainAI}
          disabled={trainingAI}
          className="w-full bg-blue-600 text-white p-3 rounded hover:bg-blue-700 disabled:bg-blue-300 mb-4"
        >
          {trainingAI ? 'Training AI...' : 'Train AI'}
        </button>

        {summary && (
          <div className="mb-6">
            <label className="block text-gray-700 text-sm font-bold mb-2">AI-Generated Summary</label>
            <textarea
              className="w-full p-2 border rounded text-black bg-gray-50"
              rows={5}
              value={summary}
              onChange={(e) => setSummary(e.target.value)}
            />
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-purple-600 text-white p-3 rounded hover:bg-purple-700 disabled:bg-purple-300"
        >
          {loading ? 'Submitting...' : 'Submit & Complete Onboarding'}
        </button>
      </form>
    </div>
  );
}
