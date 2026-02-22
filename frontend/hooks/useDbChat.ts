import { useState } from "react";

export function useDbChat() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const askDb = async (mode: "read" | "write" = "read") => {
    if (!question.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await fetch(
        mode === "read"
          ? "http://127.0.0.1:3001/api/db-chat"
          : "http://127.0.0.1:3001/api/db-write",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question }),
        },
      );

      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      setError("Failed to reach backend");
    } finally {
      setLoading(false);
    }
  };

  return {
    question,
    setQuestion,
    result,
    loading,
    error,
    askDb,
  };
}
