import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import axios from 'axios';
import { toast } from 'sonner';
import { Users, ArrowLeft } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}`;

export default function OnboardingPage({ setCurrentUser }) {
  const location = useLocation();
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [formData, setFormData] = useState({
    email: location.state?.email || '',
    name: '',
    role: 'student',
    college: '',
    graduation_year: ''
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async () => {
    if (!formData.name || !formData.email) {
      toast.error('Please fill in all required fields');
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API}/users`, formData);
      setCurrentUser(response.data);
      toast.success('Welcome to CareerConnect!');
      navigate('/dashboard');
    } catch (error) {
      console.error('Error:', error);
      toast.error(error.response?.data?.detail || 'Failed to create profile');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="border-b border-gray-200 bg-white/80 backdrop-blur-md">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <Users className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-bold text-gray-900">CareerConnect</span>
          </div>
          <Button variant="ghost" onClick={() => navigate('/')} data-testid="back-btn">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back
          </Button>
        </div>
      </header>

      {/* Onboarding Form */}
      <div className="container mx-auto px-4 py-16">
        <div className="max-w-2xl mx-auto">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-3">Create Your Profile</h1>
            <p className="text-gray-600">Let's get you started on your career journey</p>
          </div>

          <Card className="p-8 shadow-lg" data-testid="onboarding-form">
            <div className="space-y-6">
              {/* Role Selection */}
              <div>
                <Label className="text-base font-semibold mb-3 block">I am a *</Label>
                <RadioGroup
                  data-testid="role-selector"
                  value={formData.role}
                  onValueChange={(value) => handleInputChange('role', value)}
                  className="grid grid-cols-3 gap-4"
                >
                  <div>
                    <RadioGroupItem value="student" id="student" className="peer sr-only" />
                    <Label
                      htmlFor="student"
                      data-testid="role-student"
                      className="flex flex-col items-center justify-center rounded-lg border-2 border-gray-200 p-4 hover:border-blue-500 peer-data-[state=checked]:border-blue-600 peer-data-[state=checked]:bg-blue-50 cursor-pointer transition-all"
                    >
                      <span className="text-sm font-medium">Student</span>
                    </Label>
                  </div>
                  <div>
                    <RadioGroupItem value="mentor" id="mentor" className="peer sr-only" />
                    <Label
                      htmlFor="mentor"
                      data-testid="role-mentor"
                      className="flex flex-col items-center justify-center rounded-lg border-2 border-gray-200 p-4 hover:border-blue-500 peer-data-[state=checked]:border-blue-600 peer-data-[state=checked]:bg-blue-50 cursor-pointer transition-all"
                    >
                      <span className="text-sm font-medium">Mentor</span>
                    </Label>
                  </div>
                  <div>
                    <RadioGroupItem value="both" id="both" className="peer sr-only" />
                    <Label
                      htmlFor="both"
                      data-testid="role-both"
                      className="flex flex-col items-center justify-center rounded-lg border-2 border-gray-200 p-4 hover:border-blue-500 peer-data-[state=checked]:border-blue-600 peer-data-[state=checked]:bg-blue-50 cursor-pointer transition-all"
                    >
                      <span className="text-sm font-medium">Both</span>
                    </Label>
                  </div>
                </RadioGroup>
              </div>

              {/* Name */}
              <div>
                <Label htmlFor="name" className="text-base font-semibold mb-2 block">Full Name *</Label>
                <Input
                  id="name"
                  data-testid="name-input"
                  placeholder="Enter your full name"
                  value={formData.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  className="text-base"
                />
              </div>

              {/* Email */}
              <div>
                <Label htmlFor="email" className="text-base font-semibold mb-2 block">Email *</Label>
                <Input
                  id="email"
                  data-testid="email-input"
                  type="email"
                  placeholder="your.email@example.com"
                  value={formData.email}
                  onChange={(e) => handleInputChange('email', e.target.value)}
                  className="text-base"
                />
              </div>

              {/* College (for students) */}
              {(formData.role === 'student' || formData.role === 'both') && (
                <div>
                  <Label htmlFor="college" className="text-base font-semibold mb-2 block">College/University</Label>
                  <Input
                    id="college"
                    data-testid="college-input"
                    placeholder="Enter your college name"
                    value={formData.college}
                    onChange={(e) => handleInputChange('college', e.target.value)}
                    className="text-base"
                  />
                </div>
              )}

              {/* Graduation Year */}
              {(formData.role === 'student' || formData.role === 'both') && (
                <div>
                  <Label htmlFor="grad-year" className="text-base font-semibold mb-2 block">Graduation Year</Label>
                  <Input
                    id="grad-year"
                    data-testid="graduation-year-input"
                    placeholder="2025"
                    value={formData.graduation_year}
                    onChange={(e) => handleInputChange('graduation_year', e.target.value)}
                    className="text-base"
                  />
                </div>
              )}

              {/* Submit Button */}
              <Button
                data-testid="submit-profile-btn"
                onClick={handleSubmit}
                disabled={isLoading}
                className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-base py-6"
              >
                {isLoading ? 'Creating Profile...' : 'Complete Profile'}
              </Button>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}