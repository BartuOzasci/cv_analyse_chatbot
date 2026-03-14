import { BrowserRouter, Routes, Route } from "react-router-dom";
import MainLayout from "./layouts/MainLayout";
import UploadPage from "./pages/UploadPage";
import ChatbotPage from "./pages/ChatbotPage";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<MainLayout />}>
          <Route index element={<UploadPage />} />
          <Route path="chat" element={<ChatbotPage />} />
          <Route path="chat/:chatId" element={<ChatbotPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
