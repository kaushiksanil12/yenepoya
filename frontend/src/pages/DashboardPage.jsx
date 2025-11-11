import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import axios from 'axios';
import { Users, Sparkles, User, MessageSquare, ArrowRight } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}`;

export default function DashboardPage({ currentUser }) {
  const navigate = useNavigate();
  const [mentorMatches, setMentorMatches] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (currentUser && (currentUser.role === 'student' || currentUser.role === 'both')) {
      fetchMentorMatches();
    }
  }, [currentUser]);

  const fetchMentorMatches = async () => {
    setIsLoading(true);
    try {
      const response = await axios.get(`${API}/mentorship/matches/${currentUser.id}`);
      setMentorMatches(response.data.matches || []);
    } catch (error) {
      console.error('Error fetching matches:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Navigation */}
      <nav className="border-b border-gray-200 bg-white/80 backdrop-blur-md">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                <Users className="w-6 h-6 text-white" />
              </div>
              <span className="text-xl font-bold text-gray-900">CareerConnect</span>
            </div>
            <div className="flex items-center gap-4">
              <Button variant="ghost" onClick={() => navigate('/dashboard')} data-testid="nav-dashboard">Dashboard</Button>
              <Button variant="ghost" onClick={() => navigate('/ai-assistant')} data-testid="nav-ai-assistant">AI Assistant</Button>
              <Button variant="ghost" onClick={() => navigate('/mentorship')} data-testid="nav-mentorship">Mentorship</Button>
              <Button variant="outline" onClick={() => navigate('/profile')} data-testid="nav-profile">
                <User className="w-4 h-4 mr-2" />
                Profile
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Welcome back, {currentUser.name}! 👋</h1>
          <p className="text-gray-600">Here's what's happening with your career journey</p>
        </div>

        {/* Quick Actions */}
        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <Card
            data-testid="quick-action-ai"
            className="p-6 hover:shadow-lg transition-shadow cursor-pointer group"
            onClick={() => navigate('/ai-assistant')}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                <Sparkles className="w-6 h-6 text-blue-600" />
              </div>
              <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-blue-600 transition-colors" />
            </div>
            <h3 className="text-lg font-semibold mb-2 text-gray-900">AI Career Assistant</h3>
            <p className="text-sm text-gray-600">Get instant career guidance and resume feedback</p>
          </Card>

          <Card
            data-testid="quick-action-mentors"
            className="p-6 hover:shadow-lg transition-shadow cursor-pointer group"
            onClick={() => navigate('/mentorship')}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center">
                <Users className="w-6 h-6 text-purple-600" />
              </div>
              <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-purple-600 transition-colors" />
            </div>
            <h3 className="text-lg font-semibold mb-2 text-gray-900">Find Mentors</h3>
            <p className="text-sm text-gray-600">Connect with experienced professionals</p>
          </Card>

          <Card
            data-testid="quick-action-profile"
            className="p-6 hover:shadow-lg transition-shadow cursor-pointer group"
            onClick={() => navigate('/profile')}
          >
            <div className="flex items-start justify-between mb-4">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
                <User className="w-6 h-6 text-green-600" />
              </div>
              <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-green-600 transition-colors" />
            </div>
            <h3 className="text-lg font-semibold mb-2 text-gray-900">Complete Profile</h3>
            <p className="text-sm text-gray-600">Add skills and experience to get better matches</p>
          </Card>
        </div>

        {/* Recommended Mentors */}
        {(currentUser.role === 'student' || currentUser.role === 'both') && (
          <div>
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Recommended Mentors For You</h2>
              <Button variant="outline" onClick={() => navigate('/mentorship')} data-testid="view-all-mentors-btn">
                View All
              </Button>
            </div>

            {isLoading ? (
              <div className="text-center py-12">
                <p className="text-gray-500">Loading recommendations...</p>
              </div>
            ) : mentorMatches.length === 0 ? (
              <Card className="p-12 text-center" data-testid="no-matches-card">
                <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-semibold mb-2 text-gray-900">No Mentor Matches Yet</h3>
                <p className="text-gray-600 mb-4">Complete your profile to get personalized mentor recommendations</p>
                <Button onClick={() => navigate('/profile')} data-testid="complete-profile-btn">
                  Complete Profile
                </Button>
              </Card>
            ) : (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {mentorMatches.slice(0, 3).map((match, index) => (
                  <Card key={match.mentor.id} className="p-6 hover:shadow-lg transition-shadow" data-testid={`mentor-card-${index}`}>
                    <div className="flex items-center gap-3 mb-4">
                      <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
                        <span className="text-white font-semibold">{match.mentor.name.charAt(0)}</span>
                      </div>
                      <div>
                        <h3 className="font-semibold text-gray-900">{match.mentor.name}</h3>
                        <p className="text-sm text-gray-600">{match.mentor.current_role || 'Professional'}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 mb-3">
                      <div className="px-2 py-1 bg-green-100 text-green-700 text-xs font-medium rounded">
                        {match.compatibility_score}% Match
                      </div>
                    </div>
                    <p className="text-sm text-gray-600 mb-4 line-clamp-2">{match.mentor.bio || 'Experienced professional'}</p>
                    <div className="flex flex-wrap gap-1 mb-4">
                      {match.mentor.skills?.slice(0, 3).map((skill, idx) => (
                        <span key={idx} className="px-2 py-1 bg-gray-100 text-gray-700 text-xs rounded">
                          {skill}
                        </span>
                      ))}
                    </div>
                    <Button
                      data-testid={`view-mentor-btn-${index}`}
                      onClick={() => navigate('/mentorship')}
                      variant="outline"
                      className="w-full"
                    >
                      View Profile
                    </Button>
                  </Card>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}