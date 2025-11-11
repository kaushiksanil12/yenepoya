import { useState } from 'react';
import '@/App.css';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from '@/components/ui/sonner';
import HomePage from '@/pages/HomePage';
import OnboardingPage from '@/pages/OnboardingPage';
import ProfilePage from '@/pages/ProfilePage';
import AIAssistantPage from '@/pages/AIAssistantPage';
import MentorshipPage from '@/pages/MentorshipPage';
import DashboardPage from '@/pages/DashboardPage';

function App() {
  const [currentUser, setCurrentUser] = useState(null);

  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage setCurrentUser={setCurrentUser} />} />
          <Route path="/onboarding" element={<OnboardingPage setCurrentUser={setCurrentUser} />} />
          <Route path="/dashboard" element={currentUser ? <DashboardPage currentUser={currentUser} /> : <Navigate to="/" />} />
          <Route path="/profile" element={currentUser ? <ProfilePage currentUser={currentUser} setCurrentUser={setCurrentUser} /> : <Navigate to="/" />} />
          <Route path="/ai-assistant" element={currentUser ? <AIAssistantPage currentUser={currentUser} /> : <Navigate to="/" />} />
          <Route path="/mentorship" element={currentUser ? <MentorshipPage currentUser={currentUser} /> : <Navigate to="/" />} />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default App;