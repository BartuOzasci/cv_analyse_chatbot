import axios from "axios";

const API_URL = "http://127.0.0.1:8000/api";
const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 30000,
});

export const uploadCVs = async (files) => {
  const formData = new FormData();
  for (let i = 0; i < files.length; i++) {
    formData.append("files", files[i]);
  }

  const response = await apiClient.post(`/upload/`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
};

export const sendMessage = async (chatId, message) => {
  try {
    const payload = {
      mesaj: message || "",
    };

    if (chatId && !isNaN(chatId)) {
      payload.sohbet_id = parseInt(chatId);
    }

    const response = await apiClient.post(`/chat/`, payload);
    return response.data;
  } catch (error) {
    if (error.response && error.response.status === 422) {
      console.error(
        "FastAPI 422 Hata Detayı:",
        JSON.stringify(error.response.data.detail, null, 2),
      );
    }
    throw error;
  }
};

export const getChats = async () => {
  const response = await apiClient.get(`/chats/`);
  return response.data;
};

export const getChatHistory = async (chatId) => {
  const response = await apiClient.get(`/chats/${chatId}`);
  return response.data;
};

export const getDownloadUrl = (filename) => {
  return `${API_URL}/download/${filename}`;
};
