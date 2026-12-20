import { useState } from 'react';
import { Clock, ArrowRight } from 'lucide-react';

export default function AssessorQueue({ onSelectCandidate, completionRecords = {} }) {
  const [activeTab, setActiveTab] = useState('All');

  // Illustrative candidate dataset - not connected to a backend
  const candidates = [
    {
      id: 'C-1042',
      name: 'Ramesh Kumar',
      trade: 'Domestic Electrician (Demo)',
      experience: '8 years',
      tasksCompleted: '4 of 4',
      status: 'Needs score',
      statusColor: 'bg-butter text-[#29243A] border-butter-dark/60 font-bold',
      time: '12m ago',
      urgent: true
    },
    {
      id: 'C-0877',
      name: 'Suresh Patel',
      trade: 'Domestic Electrician (Demo)',
      experience: '6 years',
      tasksCompleted: '4 of 4',
      status: 'Ready for demo review',
      statusColor: 'bg-mint text-[#29243A] border-mint-dark font-bold',
      time: '1h ago',
      urgent: false
    },
    {
      id: 'C-0911',
      name: 'Anjali Verma',
      trade: 'Domestic Electrician (Demo)',
      experience: '5 years',
      tasksCompleted: '3 of 4',
      status: 'Retake asked',
      statusColor: 'bg-rose-100 text-rose-800 border-rose-200 font-semibold',
      time: '3h ago',
      urgent: false
    },
    {
      id: 'C-0654',
      name: 'Mohammed Ali',
      trade: 'Domestic Electrician (Demo)',
      experience: '10 years',
      tasksCompleted: '4 of 4',
      status: 'Adjudication',
      statusColor: 'bg-lilac text-[#29243A] border-lilac-dark font-bold',
      time: 'Yesterday',
      urgent: true
    },
  ];

  const updatedCandidates = candidates.map((candidate) => {
    const record = completionRecords[candidate.id];

    if (!record) return candidate;

    return {
      ...candidate,
      status: 'Reviewed',
      statusColor: 'bg-mint text-[#29243A] border-mint-dark font-bold',
      urgent: false,
      time: 'This session',
      completionRecord: record,
    };
  });

  const filteredCandidates = updatedCandidates.filter((c) => {
    if (activeTab === 'Reviewed') return c.status === 'Reviewed';
    if (activeTab === 'Needs score') return c.status === 'Needs score';
    if (activeTab === 'Adjudicate') return c.status === 'Adjudication';
    return true;
  });

  return (
    <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-sm">
      
      {/* Queue Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between pb-6 border-b border-slate-100 gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h2 className="text-2xl font-bold text-[#29243A]">Demo Review Queue</h2>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-100 text-[#29243A] font-semibold border border-slate-200">
              Sample Batch #12
            </span>
          </div>
          <p className="text-xs text-[#817A91]">
            Illustrative candidate records for demonstrating blind-first assessment. No actual worker evidence has been received.
          </p>
        </div>

        {/* Filter Tabs */}
        <div className="flex items-center gap-1.5 bg-[#FCFBFF] p-1 rounded-2xl border border-slate-200/80">
          {['All', 'Needs score', 'Adjudicate', 'Reviewed'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all cursor-pointer ${
                activeTab === tab
                  ? 'bg-blush text-[#29243A] font-bold shadow-xs'
                  : 'text-[#817A91] hover:text-[#29243A]'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {/* Candidate List Cards */}
      <div className="divide-y divide-slate-100 mt-2">
        {filteredCandidates.map((candidate) => (
          <div
            key={candidate.id}
            onClick={() => !candidate.completionRecord && onSelectCandidate(candidate)}
            className="py-4.5 px-3 rounded-2xl hover:bg-[#FCFBFF] transition-all flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 cursor-pointer"
          >
            <div className="flex items-start gap-4">
              <div className="w-11 h-11 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#29243A] font-bold text-sm shadow-2xs">
                {candidate.id.replace('C-', '')}
              </div>

              <div>
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="font-bold text-base text-[#29243A]">{candidate.name}</span>
                  <span className="text-xs font-mono text-[#817A91]">({candidate.id})</span>
                  <span className={`text-[10px] px-2.5 py-0.5 rounded-full border ${candidate.statusColor}`}>
                    Demo: {candidate.status}
                  </span>
                </div>
                
                <div className="flex items-center gap-3 text-xs text-[#817A91]">
                  <span>{candidate.trade}</span>
                  <span>•</span>
                  <span>Sample exp: {candidate.experience}</span>
                  <span>•</span>
                  <span>Demo tasks: {candidate.tasksCompleted}</span>
                </div>

                {candidate.completionRecord && (
                  <div className="mt-2 text-xs space-y-1">
                    <p className="font-semibold">
                      Safety outcome: {candidate.completionRecord.safetyStatus}
                    </p>
                    <p className="text-amber-800 font-semibold">
                      No official certification issued.
                    </p>
                  </div>
                )}


              </div>
            </div>

            <div className="flex items-center gap-3 self-end sm:self-center">
              <span className="text-xs text-[#817A91] flex items-center gap-1">
                <Clock className="w-3.5 h-3.5" /> {candidate.time}
              </span>
              <button
                disabled={Boolean(candidate.completionRecord)}
                onClick={(e) => {
                  e.stopPropagation();
                  if (!candidate.completionRecord) onSelectCandidate(candidate);
                }}
                className="py-2 px-4 rounded-xl text-xs font-bold bg-blush hover:bg-blush-dark text-[#29243A] shadow-xs flex items-center gap-1.5 cursor-pointer active:scale-95 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span>{candidate.completionRecord ? 'Demo Reviewed' : 'Demo Evaluation'}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Footer Info */}
      <div className="pt-6 mt-4 border-t border-slate-100 flex items-center justify-between text-xs text-[#817A91]">
        <span>Showing {filteredCandidates.length} sample candidate records</span>
        <span>Double-marking and adjudication policies require authority approval.</span>
      </div>

    </div>
  );
}
