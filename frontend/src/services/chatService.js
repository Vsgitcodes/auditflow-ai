
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  timeout: 120000,
});

export const sendChatMessage = async (conversationId, message) => {
  const response = await api.post("/api/chat/", {
    conversation_id: conversationId,
    message,
  });

  const answer = response.data.answer;

  // Supports both plain text and LangChain content-block responses.
  if (typeof answer === "string") {
    return answer;
  }

  if (Array.isArray(answer)) {
    return answer
      .filter((block) => block.type === "text")
      .map((block) => block.text)
      .join("\n");
  }

  return answer?.text || "I couldn't generate a response.";
};
