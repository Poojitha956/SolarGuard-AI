
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:5000",
});

export const predictImage = async (imageFile) => {
  const formData = new FormData();
  formData.append("image", imageFile);

  const response = await api.post("/api/predict", formData);
  return response.data;
};

export default api;
