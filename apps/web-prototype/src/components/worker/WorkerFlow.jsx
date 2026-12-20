import { useState } from 'react';
import WorkerHome from './WorkerHome';
import WorkerLanguageConsent from './WorkerLanguageConsent';
import WorkerVoiceDeclaration from './WorkerVoiceDeclaration';
import WorkerTaskPlan from './WorkerTaskPlan';
import WorkerLiveCapture from './WorkerLiveCapture';
import WorkerReviewSync from './WorkerReviewSync';

export default function WorkerFlow({ isOffline }) {
  // Navigation step state: 'home', 'language', 'declaration', 'plan', 'capture', 'review'
  const [currentStep, setCurrentStep] = useState('home');

  // Shared state
  const [selectedLanguage, setSelectedLanguage] = useState('Hindi');
  const [consentGiven, setConsentGiven] = useState(false);
  const [selectedTrade, setSelectedTrade] = useState('demo-domestic-electrician');
  const [activeTaskId, setActiveTaskId] = useState(1);
  const [completedTasks, setCompletedTasks] = useState([]);

  const handleTaskComplete = () => {
    const updatedTasks = [...new Set([...completedTasks, activeTaskId])];

    setCompletedTasks(updatedTasks);

    if (updatedTasks.length === 4) {
      setCurrentStep('review');
    } else {
      setCurrentStep('plan');
    }
  };

  const startNewDemo = () => {
    setConsentGiven(false);
    setSelectedTrade('demo-domestic-electrician');
    setActiveTaskId(1);
    setCompletedTasks([]);
    setCurrentStep('language');
  };

  return (
    <div className="flex-1 flex flex-col w-full max-w-4xl mx-auto my-auto py-4">
      {/* 1. Home Screen */}
      {currentStep === 'home' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-12 shadow-sm">
          <WorkerHome
            onStart={startNewDemo}
            onResume={startNewDemo}
          />
        </div>
      )}

      {/* 2. Language & Consent */}
      {currentStep === 'language' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-12 shadow-sm">
          <WorkerLanguageConsent
            selectedLanguage={selectedLanguage}
            setSelectedLanguage={setSelectedLanguage}
            consentGiven={consentGiven}
            setConsentGiven={setConsentGiven}
            onNext={() => setCurrentStep('declaration')}
            onBack={() => setCurrentStep('home')}
          />
        </div>
      )}

      {/* 3. Voice Declaration & QP/NOS Matching */}
      {currentStep === 'declaration' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-12 shadow-sm">
          <WorkerVoiceDeclaration
            selectedTrade={selectedTrade}
            setSelectedTrade={setSelectedTrade}
            onNext={() => {
              if (selectedTrade !== 'demo-domestic-electrician') {
                window.alert('This trade is not available in the current demo. Please select Domestic Electrician.');
                return;
              }
              setCurrentStep('plan');
            }}
            onBack={() => setCurrentStep('language')}
          />
        </div>
      )}

      {/* 4. Assessment Task Plan */}
      {currentStep === 'plan' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-10 shadow-sm">
          <WorkerTaskPlan
            completedTasks={completedTasks}
            onStartTask={(taskId) => {
              setActiveTaskId(taskId);
              setCurrentStep('capture');
            }}
            onBack={() => setCurrentStep('declaration')}
          />
        </div>
      )}

      {/* 5. Live Evidence Camera Capture */}
      {currentStep === 'capture' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-10 shadow-sm">
          <WorkerLiveCapture
            taskId={activeTaskId}
            onCaptureComplete={handleTaskComplete}
            onBack={() => setCurrentStep('plan')}
          />
        </div>
      )}

      {/* 6. Review & Sync Receipt */}
      {currentStep === 'review' && (
        <div className="bg-white border border-slate-200/80 rounded-3xl p-8 lg:p-10 shadow-sm">
          <WorkerReviewSync
            isOffline={isOffline}
            onRestart={() => setCurrentStep('home')}
          />
        </div>
      )}
    </div>
  );
}