import { useState } from 'react';
import {
  ArrowLeft, Lock, Play, CheckCircle2, AlertTriangle,
  ShieldCheck, ShieldAlert, FileSignature, Check
} from 'lucide-react';

export default function AssessorWorkspace({ candidate, onBack, onComplete }) {
  // Rubric scores: key = criterionId, value = 0, 1, or 2
  const [scores, setScores] = useState({
    isolation: null,
    cable: null,
    termination: null,
    testing: null,
  });

  const [initialScores, setInitialScores] = useState(null);
  const [isLocked, setIsLocked] = useState(false);
  const [isCompleted, setIsCompleted] = useState(false);
  const [completionRecord, setCompletionRecord] = useState(null);
  const [isReviewing, setIsReviewing] = useState(false);
  const [draftScores, setDraftScores] = useState(null);
  const [justification, setJustification] = useState('');
  const [reviewRecord, setReviewRecord] = useState(null);

  const criteria = [
    { id: 'isolation', label: 'Demo C1: Safe isolation before work', mandatory: true },
    { id: 'cable', label: 'Demo C2: Cable & MCB selection', mandatory: false },
    { id: 'termination', label: 'Demo C3: Socket termination & earth wire', mandatory: false },
    { id: 'testing', label: 'Demo C4: Testing (continuity / polarity)', mandatory: false },
  ];

  const allScored = Object.values(scores).every((val) => val !== null);

  const handleSelectScore = (criterionId, val) => {
    if (isLocked) return;
    setScores((prev) => ({ ...prev, [criterionId]: val }));
  };

  const handleLockScores = () => {
    if (!allScored || isLocked) return;

    setInitialScores({ ...scores });
    setIsLocked(true);
  };

  const handleStartReview = () => {
    if (!isLocked || isCompleted || isReviewing || reviewRecord) return;

    setDraftScores({ ...scores });
    setJustification('');
    setIsReviewing(true);
  };

  const handleDraftScore = (criterionId, value) => {
    if (!isReviewing || isCompleted) return;
    if (!Object.hasOwn(scores, criterionId)) return;
    if (![0, 1, 2].includes(value)) return;

    setDraftScores((prev) => ({
      ...prev,
      [criterionId]: value,
    }));
  };

  const handleConfirmReview = () => {
    if (!isReviewing || isCompleted || !draftScores) return;
    if (!justification.trim()) return;

    const changed = Object.keys(initialScores).some(
      (key) => initialScores[key] !== draftScores[key]
    );

    setReviewRecord({
      initialScores: { ...initialScores },
      finalScores: { ...draftScores },
      action: changed ? 'revised' : 'retained',
      justification: justification.trim(),
      timestamp: new Date().toISOString(),
    });

    setScores({ ...draftScores });
    setIsReviewing(false);
    setDraftScores(null);
    setJustification('');
  };

  const handleCancelReview = () => {
    setIsReviewing(false);
    setDraftScores(null);
    setJustification('');
  };

  // Illustrative score summary - not a certification policy
  const totalScore = Object.values(scores).reduce(
    (acc, curr) => acc + (curr ?? 0),
    0
  );

  // No approved occupational assessment policy is configured.
  const [safetyStatus, setSafetyStatus] = useState('pending');

  return (
    <div className="bg-white border border-slate-200/80 rounded-3xl p-6 lg:p-8 shadow-sm">

      {/* Top Bar */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between pb-6 border-b border-slate-100 gap-4 mb-6">
        <div className="flex items-center gap-3">
          <button onClick={() => {
            if (completionRecord) {
              onComplete?.(completionRecord);
            } else {
              onBack?.();
            }
          }} className="p-2 hover:bg-slate-100 rounded-xl text-[#29243A] cursor-pointer">
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-[#29243A]">
                {candidate?.name || 'Ramesh Kumar'}
              </h2>
              <span className="text-xs font-mono text-[#817A91]">
                ({candidate?.id || 'C-1042'})
              </span>
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-[#29243A] border border-slate-200">
                Task 1: Socket Point
              </span>
            </div>
            <p className="text-xs text-[#817A91] mt-0.5">
              Demo trade: Domestic Electrician • Official QP/NOS verification pending
            </p>
          </div>
        </div>

        {/* Status Pill */}
        <div className="flex items-center gap-2">
          <span className="text-xs px-3 py-1 rounded-full bg-amber-50 text-amber-900 font-bold border border-amber-200 flex items-center gap-1.5">
            <ShieldAlert className="w-3.5 h-3.5 text-amber-700" /> Attestation Not Implemented
          </span>
        </div>
      </div>

      {/* 3-Column Blind-First Assessment Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">

        {/* ════════════════════════════════════════
            COL 1: VIDEO EVIDENCE PLAYER (4 Cols)
           ════════════════════════════════════════ */}
        <div className="lg:col-span-4 flex flex-col justify-between space-y-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-[#29243A] block mb-2">
              1. Illustrative Evidence
            </span>

            {/* Video Viewport Mockup */}
            <div className="w-full h-52 bg-slate-950 rounded-2xl relative overflow-hidden flex flex-col items-center justify-center shadow-inner mb-3">
              <div className="w-12 h-12 rounded-full bg-white/20 hover:bg-white/30 backdrop-blur flex items-center justify-center text-white cursor-pointer transition-all">
                <Play className="w-5 h-5 ml-0.5" />
              </div>
              <span className="absolute bottom-2.5 right-3 text-[10px] text-white/70 font-mono bg-black/60 px-2 py-0.5 rounded">
                Video placeholder
              </span>
              <span className="absolute top-2.5 left-3 text-[10px] font-bold text-butter bg-black/60 px-2 py-0.5 rounded-full">
                Sample challenge: LAMP
              </span>
            </div>

            {/* Metadata Tags */}
            <div className="text-[11px] text-[#817A91] space-y-1 mb-4 font-mono bg-[#FCFBFF] p-3 rounded-xl border border-slate-200/70">
              <div>• Sample hash: sha256:9f2c...e1 (Not verified)</div>
              <div>• Sample GPS: 28.6139° N, 77.2090° E (Not verified)</div>
              <div>• Sample device: Pixel 7a (Not attested)</div>
            </div>

            {/* Audio Transcript */}
            <div className="bg-[#FCFBFF] border border-slate-200/80 rounded-2xl p-3.5 shadow-2xs">
              <span className="text-[10px] font-bold uppercase tracking-wider text-[#29243A] block mb-1">
                Sample Audio Transcript (Hindi)
              </span>
              <p className="text-xs text-[#29243A] italic leading-relaxed">
                "Pehle maine main board se MCB isolate kiya. Tester lagakar dekha koi supply nahi hai. Uske baad 3-pin socket me red phase aur black neutral ko tight kiya."
              </p>
            </div>
          </div>
        </div>


        {/* ════════════════════════════════════════
            COL 2: BLIND RUBRIC SCORING (4 Cols)
           ════════════════════════════════════════ */}
        <div className="lg:col-span-4 bg-[#FCFBFF] border border-slate-200/80 rounded-2xl p-5 flex flex-col justify-between shadow-2xs">
          <div>
            <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-200/70">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-[#29243A] block">
                  2. Illustrative Blind Scoring
                </span>
                <span className="text-[10px] text-[#817A91]">Demo rubric - expert approval pending</span>
              </div>
              <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-slate-100 text-[#29243A]">
                Demo score: {totalScore}/8
              </span>
            </div>

            {/* Criteria List */}
            <div className="space-y-4">
              {criteria.map((c) => (
                <div key={c.id} className="bg-white border border-slate-200/70 rounded-xl p-3 shadow-2xs">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-bold text-[#29243A]">
                      {c.label}
                    </span>
                    {c.mandatory && (
                      <span className="text-[9px] font-bold px-1.5 py-0.5 rounded bg-butter text-[#29243A] border border-butter-dark/40">
                        Demo Safety Gate
                      </span>
                    )}
                  </div>

                  {/* 0, 1, 2 Score Buttons */}
                  <div className="flex gap-2">
                    {[
                      { val: 0, label: '0 Not Done' },
                      { val: 1, label: '1 Partial' },
                      { val: 2, label: '2 Competent' },
                    ].map(({ val, label }) => {
                      const isSelected = scores[c.id] === val;
                      return (
                        <button
                          key={val}
                          disabled={isLocked}
                          onClick={() => handleSelectScore(c.id, val)}
                          className={`flex-1 py-1.5 px-2 rounded-lg text-[11px] font-semibold transition-all cursor-pointer ${
                            isSelected
                              ? 'bg-blush text-[#29243A] shadow-xs font-bold ring-1 ring-blush-dark'
                              : 'bg-slate-50 text-[#817A91] hover:bg-slate-100 border border-slate-200/70'
                          } ${isLocked ? 'cursor-not-allowed opacity-90' : ''}`}
                        >
                          {label}
                        </button>
                      );
                    })}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Lock Score Action */}
          <div className="pt-4 mt-4 border-t border-slate-200/70">
            {!isLocked ? (
              <button
                onClick={handleLockScores}
                disabled={!allScored}
                className={`w-full py-3 px-4 rounded-xl text-xs font-bold flex items-center justify-center gap-2 transition-all cursor-pointer ${
                  allScored
                    ? 'bg-slate-900 hover:bg-slate-800 text-white shadow-xs active:scale-[0.99]'
                    : 'bg-slate-100 text-slate-400 cursor-not-allowed border border-slate-200'
                }`}
              >
                <Lock className="w-3.5 h-3.5" />
                <span>Lock Score to Reveal Demo Hints</span>
              </button>
            ) : (
              <div className="p-2.5 rounded-xl bg-mint/50 border border-mint text-center text-xs font-bold text-[#29243A] flex items-center justify-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-700" />
                <span>
                  Initial Demo Scores Locked
                  {initialScores && ` (${Object.values(initialScores).reduce((sum, value) => sum + value, 0)}/8)`}
                </span>
              </div>
            )}
          </div>
        </div>


        {/* ════════════════════════════════════════
            COL 3: AI HINTS & SAFETY GATE (4 Cols)
           ════════════════════════════════════════ */}
        <div className="lg:col-span-4 flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
              <span className="text-xs font-bold uppercase tracking-wider text-[#29243A]">
                3. Demo Hints & Safety Gate
              </span>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-lilac/40 text-[#29243A] font-bold">
                Simulated Assistance
              </span>
            </div>

            {/* If Locked, Reveal AI Hints */}
            {isLocked ? (
              <div className="space-y-3">
                {/* AI Hint 1 */}
                <div className="p-3 bg-mint/40 border border-mint rounded-xl text-xs shadow-2xs">
                  <div className="font-bold text-[#29243A] flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-emerald-700" /> Sample hint: Review visible PPE
                  </div>
                  <div className="text-[10px] text-emerald-800 mt-0.5">
                    Illustrative hint. No PPE detection performed.
                  </div>
                </div>

                {/* AI Hint 2 */}
                <div className="p-3 bg-butter/40 border border-butter rounded-xl text-xs shadow-2xs">
                  <div className="font-bold text-[#29243A] flex items-center gap-1.5">
                    <AlertTriangle className="w-4 h-4 text-amber-800" /> Sample hint: Review testing equipment
                  </div>
                  <div className="text-[10px] text-amber-800 mt-0.5">
                    Illustrative hint. No tool detection performed.
                  </div>
                </div>

                {/* AI Hint 3 */}
                <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs shadow-2xs">
                  <div className="font-bold text-rose-800 flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 text-rose-600" /> Sample alert: Review safe isolation
                  </div>
                  <div className="text-[10px] text-rose-700 mt-0.5">
                    No vision analysis performed. The assessor retains final judgement.
                  </div>
                </div>

                {/* Post-Hint Score Review */}
                <div className="mt-4 p-4 rounded-2xl bg-[#FCFBFF] border border-slate-200 shadow-sm">

                  <h3 className="text-xs font-bold uppercase tracking-wider text-[#29243A] mb-2">
                    Assessor Score Review
                  </h3>

                  <p className="text-[11px] text-[#817A91] mb-3">
                    Review the illustrative hints. Only the assessor can retain or revise scores.
                  </p>

                  {!isReviewing && !reviewRecord && (
                    <button
                      onClick={handleStartReview}
                      disabled={isCompleted}
                      className="w-full py-2.5 rounded-xl bg-blush hover:bg-blush-dark text-xs font-bold text-[#29243A] cursor-pointer disabled:opacity-50"
                    >
                      Review Initial Scores
                    </button>
                  )}

                  {isReviewing && draftScores && (
                    <div className="space-y-3">

                      {criteria.map((criterion) => (
                        <div
                          key={criterion.id}
                          className="p-3 bg-white border border-slate-200 rounded-xl"
                        >
                          <p className="text-xs font-bold mb-1">
                            {criterion.label}
                          </p>

                          <p className="text-[10px] text-[#817A91] mb-2">
                            Initial score: {initialScores[criterion.id]}
                          </p>

                          <div className="flex gap-2">
                            {[0, 1, 2].map((value) => (
                              <button
                                key={value}
                                onClick={() => handleDraftScore(criterion.id, value)}
                                aria-pressed={draftScores[criterion.id] === value}
                                className={`flex-1 py-2 rounded-lg text-xs font-bold cursor-pointer ${
                                  draftScores[criterion.id] === value
                                    ? 'bg-blush border border-blush-dark'
                                    : 'bg-slate-100 border border-slate-200'
                                }`}
                              >
                                {value}
                              </button>
                            ))}
                          </div>
                        </div>
                      ))}

                      <div>
                        <label
                          htmlFor="review-justification"
                          className="text-xs font-bold block mb-1"
                        >
                          Review Justification (Required)
                        </label>

                        <textarea
                          id="review-justification"
                          value={justification}
                          onChange={(event) => setJustification(event.target.value)}
                          placeholder="Explain why you retained or revised the scores..."
                          rows={4}
                          className="w-full p-3 text-xs rounded-xl border border-slate-200 bg-white resize-y"
                        />
                      </div>

                      <div className="flex gap-2">
                        <button
                          onClick={handleCancelReview}
                          className="flex-1 py-2.5 bg-slate-100 rounded-xl text-xs font-bold cursor-pointer"
                        >
                          Cancel
                        </button>

                        <button
                          onClick={handleConfirmReview}
                          disabled={!justification.trim()}
                          className="flex-1 py-2.5 bg-blush rounded-xl text-xs font-bold cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          Confirm Review
                        </button>
                      </div>
                    </div>
                  )}

                  {reviewRecord && (
                    <div
                      role="status"
                      className="p-3 rounded-xl bg-mint/40 border border-mint text-xs font-bold"
                    >
                      Demo review completed: {reviewRecord.action}
                    </div>
                  )}

                </div>

                {/* Local Demo Assessment History */}
                {reviewRecord && (
                  <div className="mt-4 p-4 rounded-2xl bg-white border border-slate-200 shadow-sm">

                    <h3 className="text-xs font-bold uppercase tracking-wider text-[#29243A] mb-2">
                      Demo Assessment History
                    </h3>

                    <p className="text-[10px] text-[#817A91] mb-3">
                      Session-only review record. Not a persistent or tamper-evident audit log.
                    </p>

                    <div className="space-y-2">
                      {criteria.map((criterion) => {
                        const before = reviewRecord.initialScores[criterion.id];
                        const after = reviewRecord.finalScores[criterion.id];
                        const changed = before !== after;

                        return (
                          <div
                            key={criterion.id}
                            className="p-2.5 rounded-xl bg-slate-50 border border-slate-200"
                          >
                            <p className="text-xs font-semibold mb-1">
                              {criterion.label}
                            </p>

                            <div className="flex items-center justify-between text-[11px]">
                              <span>Initial: {before}</span>
                              <span>Final: {after}</span>

                              <span className={`px-2 py-0.5 rounded font-bold ${
                                changed
                                  ? 'bg-butter text-amber-900'
                                  : 'bg-mint/50 text-emerald-800'
                              }`}>
                                {changed ? 'Revised' : 'Retained'}
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>

                    <div className="mt-3 p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-2">

                      <p>
                        <strong>Review action:</strong> {reviewRecord.action}
                      </p>

                      <p className="break-words whitespace-pre-wrap">
                        <strong>Justification:</strong> {reviewRecord.justification}
                      </p>

                      <p className="text-[10px] text-[#817A91] break-all">
                        Local review timestamp: {reviewRecord.timestamp}
                      </p>

                    </div>
                  </div>
                )}

                {/* Illustrative Safety Gate */}
                <div className="mt-4 p-4 rounded-2xl bg-[#FCFBFF] border border-slate-200 shadow-sm">

                  <h3 className="text-xs font-bold uppercase tracking-wider text-[#29243A] mb-2">
                    Demo Safety Gate
                  </h3>

                  <p className="text-[11px] text-[#817A91] mb-3">
                    Assessor-controlled safety review. Official safety criteria and assessment policies require approval.
                  </p>

                  {!reviewRecord ? (
                    <div className="p-3 bg-slate-100 rounded-xl text-xs font-semibold">
                      Awaiting assessor score review.
                    </div>
                  ) : (
                    <div className="space-y-3">

                      <label
                        htmlFor="demo-safety-status"
                        className="block text-xs font-bold"
                      >
                        Illustrative Safety Outcome
                      </label>

                      <select
                        id="demo-safety-status"
                        value={safetyStatus}
                        disabled={isCompleted}
                        onChange={(event) => setSafetyStatus(event.target.value)}
                        className="w-full p-2.5 rounded-xl border border-slate-200 bg-white text-xs"
                      >
                        <option value="pending">
                          Select safety outcome
                        </option>

                        <option value="failed">
                          Mandatory safety criterion failed
                        </option>

                        <option value="insufficient">
                          Insufficient safety evidence
                        </option>

                        <option value="satisfied">
                          Illustrative safety criterion satisfied
                        </option>
                      </select>

                      {safetyStatus === 'pending' && (
                        <div role="status" className="p-3 rounded-xl bg-slate-100 text-xs font-bold">
                          Awaiting safety review.
                        </div>
                      )}

                      {safetyStatus === 'failed' && (
                        <div role="status" className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs font-bold text-rose-800">
                          Certification blocked: mandatory safety failure.
                          Total score cannot override this failure.
                        </div>
                      )}

                      {safetyStatus === 'insufficient' && (
                        <div role="status" className="p-3 rounded-xl bg-butter/40 border border-butter text-xs font-bold text-amber-900">
                          Certification blocked: insufficient safety evidence.
                        </div>
                      )}

                      {safetyStatus === 'satisfied' && (
                        <div role="status" className="p-3 rounded-xl bg-mint/40 border border-mint text-xs font-bold">
                          Illustrative safety check satisfied.
                          Approved assessment policy is still required.
                        </div>
                      )}

                    </div>
                  )}

                  <div className="mt-3 p-3 rounded-xl bg-slate-100 border border-slate-200 text-xs">
                    <strong>Certification unavailable.</strong>
                    <p className="mt-1 text-[10px] text-[#817A91]">
                      No approved occupational assessment policy is configured.
                      This prototype cannot issue an official decision.
                    </p>
                  </div>

                </div>
              </div>
            ) : (
              /* Hidden Banner before Lock */
              <div className="h-64 border-2 border-dashed border-slate-200 rounded-2xl p-6 flex flex-col items-center justify-center text-center">
                <Lock className="w-8 h-8 text-slate-300 mb-2" />
                <h4 className="text-xs font-bold text-[#29243A]">Demo Hints are Hidden</h4>
                <p className="text-[11px] text-[#817A91] mt-1 max-w-xs">
                  Score the candidate on the rubric in Column 2 and click <strong>"Lock Score"</strong> to reveal illustrative evidence-review hints.
                </p>
              </div>
            )}
          </div>

          {/* Demo Completion Receipt */}
          {completionRecord && (
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-2">

              <h3 className="font-bold">
                Demo Completion Receipt
              </h3>

              <p>Candidate: {completionRecord.candidateId ?? 'Sample candidate'}</p>

              <p>Safety outcome: {completionRecord.safetyStatus}</p>

              <p>Review action: {completionRecord.review.action}</p>

              <p className="break-all">
                Completed: {completionRecord.completedAt}
              </p>

              <p className="font-bold text-amber-800">
                No official certification issued.
              </p>

              <p className="text-[10px] text-[#817A91]">
                Local session record only. No digital signature or trusted timestamp.
              </p>

              <button
                onClick={() => onComplete?.(completionRecord)}
                className="w-full py-2.5 rounded-xl bg-slate-900 text-white font-bold cursor-pointer"
              >
                Return to Demo Queue
              </button>

            </div>
          )}

          {/* Human-Controlled Demo Completion */}
          {isLocked && reviewRecord && !isReviewing && safetyStatus !== 'pending' && (
            <div className="pt-4 border-t border-slate-100">
              {!isCompleted ? (
                <button
                  onClick={() => {
                    if (!isLocked || !reviewRecord || isReviewing || isCompleted) return;

                    if (!['failed', 'insufficient', 'satisfied'].includes(safetyStatus)) return;

                    setCompletionRecord({
                      candidateId: candidate?.id ?? null,
                      review: reviewRecord,
                      safetyStatus,
                      certificationIssued: false,
                      completedAt: new Date().toISOString(),
                    });

                    setIsCompleted(true);
                  }}
                  className="w-full py-3 px-4 rounded-xl text-xs font-bold bg-blush hover:bg-blush-dark text-[#29243A] shadow-md shadow-blush/20 flex items-center justify-center gap-2 cursor-pointer active:scale-95 transition-all"
                >
                  <FileSignature className="w-4 h-4" />
                  <span>Complete Demo Assessment</span>
                </button>
              ) : (
                <div className="p-3 bg-mint text-[#29243A] rounded-xl text-center text-xs font-bold flex items-center justify-center gap-1.5">
                  <Check className="w-4 h-4 text-emerald-800" />
                  <span>Demo Assessment Completed</span>
                </div>
              )}
            </div>
          )}

        </div>

      </div>

    </div>
  );
}