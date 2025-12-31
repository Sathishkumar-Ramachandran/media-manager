import React from "react";

export default function AgentQuestionnaire({ questions, onAnswer }) {
  if (!questions) return null;
  return (
    <div>
      <h2 className="font-semibold mb-2">AI Questions</h2>
      {Array.isArray(questions)
        ? questions.map((q, i) => (
            <div key={i} className="mb-2">
              <label className="block mb-1">{q.question || q}</label>
              <input
                className="w-full border p-2"
                onChange={(e) => onAnswer(q.id || i, e.target.value)}
              />
            </div>
          ))
        : <div>{questions}</div>}
    </div>
  );
}
