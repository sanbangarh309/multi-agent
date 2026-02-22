"use client";

import { useDbChat } from "@/hooks/useDbChat";

export default function DbChatPanel() {
  const { question, setQuestion, result, loading, error, askDb } = useDbChat();

  return (
    <div className="border rounded p-4 mt-8 bg-gray-50">
      <h2 className="text-lg font-bold mb-2">🗄️ Chat with Database</h2>

      <textarea
        className="w-full border p-2 rounded mb-2 text-sm"
        rows={3}
        placeholder="Example: How many customers visited today?"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />

      <div className="flex gap-2 mb-2">
        <button
          onClick={() => askDb("read")}
          disabled={loading}
          className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm"
        >
          {loading ? "Asking..." : "Ask (Read-only)"}
        </button>

        <button
          onClick={() => askDb("write")}
          disabled={loading}
          className="bg-orange-600 hover:bg-orange-700 text-white px-3 py-1 rounded text-sm"
        >
          {loading ? "Running..." : "Write (Insert/Update/Delete)"}
        </button>
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}

      {result && (
        <div className="mt-3 text-sm">
          <p className="font-semibold">Generated SQL:</p>
          <pre className="bg-black text-green-400 p-2 rounded text-xs overflow-x-auto">
            {result.sql}
          </pre>

          {result.rows && (
            <>
              <p className="font-semibold mt-2">Result:</p>
              <pre className="bg-white p-2 border rounded text-xs overflow-x-auto">
                {JSON.stringify(result.rows, null, 2)}
              </pre>
            </>
          )}

          {result.affected_rows !== undefined && (
            <p className="mt-2">
              ✅ Affected rows: <b>{result.affected_rows}</b>
            </p>
          )}

          {result.error && (
            <p className="text-red-600 mt-2">❌ {result.error}</p>
          )}
        </div>
      )}
    </div>
  );
}
