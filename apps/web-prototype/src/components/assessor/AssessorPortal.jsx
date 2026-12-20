import { useState } from 'react';
import AssessorQueue from './AssessorQueue';
import AssessorWorkspace from './AssessorWorkspace';

export default function AssessorPortal() {
  const [currentView, setCurrentView] = useState('queue'); // 'queue' or 'workspace'
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [completionRecords, setCompletionRecords] = useState({});

  const handleSelectCandidate = (candidate) => {
    if (!candidate?.id || completionRecords[candidate.id]) return;

    setSelectedCandidate(candidate);
    setCurrentView('workspace');
  };

  const handleBackToQueue = () => {
    setCurrentView('queue');
  };

  const handleEvaluationComplete = (record) => {
    if (!record?.candidateId || !selectedCandidate) return;
    if (record.candidateId !== selectedCandidate.id) return;
    if (!record.review || record.certificationIssued !== false) return;

    if (!['failed', 'insufficient', 'satisfied'].includes(record.safetyStatus)) return;

    setCompletionRecords((previous) => {
      if (previous[record.candidateId]) return previous;

      return {
        ...previous,
        [record.candidateId]: record,
      };
    });

    setSelectedCandidate(null);
    setCurrentView('queue');
  };

  return (
    <div className="flex-1 flex flex-col w-full">
      {currentView === 'queue' ? (
        <AssessorQueue
          onSelectCandidate={handleSelectCandidate}
          completionRecords={completionRecords}
        />
      ) : (
        <AssessorWorkspace
          candidate={selectedCandidate}
          onBack={handleBackToQueue}
          onComplete={handleEvaluationComplete}
        />
      )}
    </div>
  );
}