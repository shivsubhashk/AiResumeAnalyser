import React, { useState } from 'react';
import AuthModal from './components/AuthModal';
import { useAuth, getAuthHeader } from './components/AuthContext';

const API_BASE = 'http://localhost:8080/api';
const AI_BASE = 'http://localhost:8000';
const BACKEND_BASE = 'http://localhost:8080/api';

function App() {
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jdText, setJdText] = useState('');
  const [resumePreview, setResumePreview] = useState('');
  const [jdPreview, setJdPreview] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [matchResults, setMatchResults] = useState<any>(null);
  const [rewrittenBullets, setRewrittenBullets] = useState<any[]>([]);
  const [rewriting, setRewriting] = useState(false);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [coverLetter, setCoverLetter] = useState('');
  const [coverLoading, setCoverLoading] = useState(false);
  const [showCover, setShowCover] = useState(false);
  const [latexContent, setLatexContent] = useState('');
  const [latexLoading, setLatexLoading] = useState(false);
  const [showLatex, setShowLatex] = useState(false);
  const [latexPdfLoading, setLatexPdfLoading] = useState(false);
  const [feedback, setFeedback] = useState<any>(null);
  const [feedbackLoading, setFeedbackLoading] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [versions, setVersions] = useState<any[]>([]);
  const [showVersions, setShowVersions] = useState(false);
  const [versionName, setVersionName] = useState('');
  const [versionNotes, setVersionNotes] = useState('');
  const [savingVersion, setSavingVersion] = useState(false);
  const [bulkResults, setBulkResults] = useState<any>(null);
  const [bulkLoading, setBulkLoading] = useState(false);
  const [showBulk, setShowBulk] = useState(false);
  const { user, token, logout } = useAuth();
  const [authOpen, setAuthOpen] = useState(false);
  const [rewritingRequestId, setRewritingRequestId] = useState<string | null>(null);
  const [rewritingStatus, setRewritingStatus] = useState<'pending' | 'completed' | null>(null);
  const [rewritingResult, setRewritingResult] = useState<any>(null);

  const uploadFile = async (file: File, endpoint: string) => {
    const formData = new FormData();
    formData.append('file', file);
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error('Upload failed');
      const text = await res.text();
      return text;
    } catch (e: any) {
      setError(e.message || 'Error uploading file');
      return '';
    } finally {
      setLoading(false);
    }
  };

  const handleResumeChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    setResumeFile(file);
    setResumePreview('');
    setMatchResults(null);
    if (file) {
      const text = await uploadFile(file, '/upload-resume');
      setResumePreview(text);
    }
  };

  const handleJdTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const text = e.target.value;
    setJdText(text);
    setJdPreview(text);
    setMatchResults(null);
  };

  const handleMatch = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    if (!resumePreview || !jdText.trim()) {
      setError('Please upload a resume and paste a job description');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/match`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          resumeText: resumePreview,
          jdText: jdText
        }),
      });
      if (!res.ok) throw new Error('Matching failed');
      const results = await res.json();
      setMatchResults(results);
    } catch (e: any) {
      setError(e.message || 'Error matching resume');
    } finally {
      setLoading(false);
    }
  };

  const handleRewrite = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    if (!resumePreview || !jdText.trim()) {
      setError('Please upload a resume and paste a job description');
      return;
    }
    setRewriting(true);
    setError('');
    setRewritingRequestId(null);
    setRewritingStatus(null);
    setRewritingResult(null);
    try {
      // Send rewrite request to backend
      const res = await fetch(`${BACKEND_BASE}/rewrite`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeader(token) },
        body: JSON.stringify({ resumeText: resumePreview, jobDescription: jdText, userId: user.id })
      });
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Rewrite request failed');
      setRewritingRequestId(data.requestId);
      setRewritingStatus('pending');
      // Start polling for result
      pollRewriteStatus(data.requestId);
    } catch (e: any) {
      setError(e.message || 'Error requesting rewrite');
      setRewriting(false);
    }
  };

  const pollRewriteStatus = async (requestId: string) => {
    let attempts = 0;
    const maxAttempts = 30;
    const poll = async () => {
      try {
        const res = await fetch(`${BACKEND_BASE}/rewrite/status/${requestId}`);
        const data = await res.json();
        if (data.success && data.status === 'completed') {
          setRewritingStatus('completed');
          setRewritingResult(data.result);
          setRewriting(false);
          return;
        }
        if (attempts < maxAttempts) {
          attempts++;
          setTimeout(poll, 2000);
        } else {
          setError('Rewrite timed out. Please try again.');
          setRewriting(false);
        }
      } catch (e: any) {
        setError('Error polling rewrite status');
        setRewriting(false);
      }
    };
    poll();
  };

  const handleDownloadPDF = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    setPdfLoading(true);
    setError('');
    try {
      const res = await fetch(`${AI_BASE}/generate-section-pdf`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resume_text: resumePreview, jd_text: jdText })
      });
      if (!res.ok) throw new Error('PDF generation failed');
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'PDF generation failed');
      
      // Convert base64 to blob and download
      const byteCharacters = atob(data.data);
      const byteNumbers = new Array(byteCharacters.length);
      for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i);
      }
      const byteArray = new Uint8Array(byteNumbers);
      const blob = new Blob([byteArray], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'resume-analysis.pdf';
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e.message || 'Error generating PDF');
    } finally {
      setPdfLoading(false);
    }
  };

  const handleGenerateCover = async () => {
    setCoverLoading(true);
    setError('');
    setShowCover(false);
    try {
      const summary = rewrittenBullets.length > 0
        ? rewrittenBullets.map(b => b.rewritten).join(' ')
        : resumePreview;
      const res = await fetch(`${API_BASE}/generate-cover-letter`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resumeSummary: summary, jobDescription: jdText })
      });
      if (!res.ok) throw new Error('Cover letter generation failed');
      const data = await res.json();
      setCoverLetter(data.coverLetter || '');
      setShowCover(true);
    } catch (e: any) {
      setError(e.message || 'Error generating cover letter');
    } finally {
      setCoverLoading(false);
    }
  };

  const handleCopyCover = () => {
    navigator.clipboard.writeText(coverLetter);
  };

  const handleDownloadCover = () => {
    const blob = new Blob([coverLetter], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'cover_letter.txt';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  const handleGenerateLatex = async () => {
    setLatexLoading(true);
    setError('');
    setShowLatex(false);
    try {
      const textToUse = rewrittenBullets.length > 0
        ? rewrittenBullets.map(b => b.rewritten).join('\n')
        : resumePreview;
      
      const res = await fetch(`${API_BASE}/generate-latex-resume`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resumeText: textToUse, jobDescription: jdText, fileName: 'resume.tex' })
      });
      
      if (!res.ok) {
        const errorText = await res.text();
        throw new Error('LaTeX generation failed: ' + errorText);
      }
      
      const data = await res.json();
      setLatexContent(data.latexContent || '');
      setShowLatex(true);
    } catch (e: any) {
      setError(e.message || 'Error generating LaTeX');
    } finally {
      setLatexLoading(false);
    }
  };

  const handleDownloadLatex = () => {
    const blob = new Blob([latexContent], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'resume.tex';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  const handleCopyLatex = () => {
    navigator.clipboard.writeText(latexContent);
  };

  const handleDownloadLatexPDF = async () => {
    setLatexPdfLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/generate-latex-pdf`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ latexContent: latexContent })
      });
      if (!res.ok) throw new Error('PDF generation failed');
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'resume.pdf';
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e.message || 'Error generating PDF');
    } finally {
      setLatexPdfLoading(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-emerald-600';
    if (score >= 60) return 'text-amber-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 80) return 'bg-emerald-50 border-emerald-200';
    if (score >= 60) return 'bg-amber-50 border-amber-200';
    return 'bg-red-50 border-red-200';
  };

  const handleGenerateFeedback = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    if (!resumePreview || !jdText.trim() || !matchResults) {
      setError('Please upload a resume, paste a job description, and run ATS matching first');
      return;
    }
    
    setFeedbackLoading(true);
    setError('');
    setShowFeedback(false);
    
    try {
      const res = await fetch(`${AI_BASE}/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_text: resumePreview,
          jd_text: jdText,
          ats_score: matchResults.score,
          section_analysis: matchResults.sectionAnalysis || {}
        })
      });
      
      if (!res.ok) throw new Error('Feedback generation failed');
      
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Feedback generation failed');
      
      setFeedback(data.data);
      setShowFeedback(true);
    } catch (e: any) {
      setError(e.message || 'Error generating feedback');
    } finally {
      setFeedbackLoading(false);
    }
  };

  const handleSaveVersion = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    if (!resumePreview || !jdText.trim() || !versionName.trim()) {
      setError('Please provide resume, job description, and version name');
      return;
    }
    
    setSavingVersion(true);
    setError('');
    
    try {
      const res = await fetch(`${AI_BASE}/save-version`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeader(token) },
        body: JSON.stringify({
          resume_text: resumePreview,
          jd_text: jdText,
          version_name: versionName,
          user_notes: versionNotes
        })
      });
      
      if (!res.ok) throw new Error('Version save failed');
      
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Version save failed');
      
      setVersionName('');
      setVersionNotes('');
      alert(`Version '${data.data.version_id}' saved successfully with ATS score: ${data.data.ats_score}%`);
    } catch (e: any) {
      setError(e.message || 'Error saving version');
    } finally {
      setSavingVersion(false);
    }
  };

  const handleLoadVersions = async () => {
    setError('');
    
    try {
      const res = await fetch(`${AI_BASE}/get-versions`, {
        headers: getAuthHeader(token)
      });
      
      if (!res.ok) throw new Error('Failed to load versions');
      
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Failed to load versions');
      
      setVersions(data.data);
      setShowVersions(true);
    } catch (e: any) {
      setError(e.message || 'Error loading versions');
    }
  };

  const handleBulkCompare = async () => {
    if (!user) {
      setAuthOpen(true);
      return;
    }
    if (!resumePreview || !jdText.trim()) {
      setError('Please upload a resume and paste a job description');
      return;
    }
    
    setBulkLoading(true);
    setError('');
    setShowBulk(false);
    
    try {
      // For demo, we'll create multiple variations of the JD
      const jdVariations = [
        jdText,
        jdText.replace(/Python/g, 'Java').replace(/React/g, 'Angular'),
        jdText.replace(/Software Engineer/g, 'Senior Developer').replace(/AWS/g, 'Azure'),
        jdText.replace(/web development/g, 'mobile development').replace(/JavaScript/g, 'Swift')
      ];
      
      const res = await fetch(`${AI_BASE}/bulk-compare`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeader(token) },
        body: JSON.stringify({
          resume_text: resumePreview,
          job_descriptions: jdVariations
        })
      });
      
      if (!res.ok) throw new Error('Bulk comparison failed');
      
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Bulk comparison failed');
      
      setBulkResults(data.data);
      setShowBulk(true);
    } catch (e: any) {
      setError(e.message || 'Error performing bulk comparison');
    } finally {
      setBulkLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
      <div>
                <h1 className="text-xl font-bold text-gray-900">AI Resume Optimizer</h1>
                <p className="text-xs text-gray-500">Powered by Advanced NLP & AI</p>
              </div>
            </div>
            <div className="flex items-center space-x-4 text-xs text-gray-500">
              <span className="flex items-center">
                <div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>
                AI Service Ready
              </span>
              {user ? (
                <div className="flex items-center space-x-2">
                  <span className="text-gray-700 font-medium">{user.email}</span>
                  <button onClick={logout} className="btn-secondary px-2 py-1 text-xs">Logout</button>
                </div>
              ) : (
                <button onClick={() => setAuthOpen(true)} className="btn-primary px-3 py-1 text-xs">Login</button>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Upload Section */}
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Resume Input (Upload only) */}
          <div className="flex-1 flex flex-col min-h-[420px] glass border border-blue-200 shadow-xl rounded-2xl p-8 transition-all duration-300 hover:shadow-2xl bg-gradient-to-br from-white/80 to-blue-50/60 backdrop-blur-md">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-500 rounded-xl flex items-center justify-center shadow-md">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <h2 className="text-lg font-bold text-gray-900 tracking-tight">Resume <span className="font-normal text-blue-600">(Upload)</span></h2>
            </div>
            <div className="flex flex-col gap-6 flex-1 justify-center">
              {/* File Upload only */}
              <div className={`border-2 rounded-xl p-6 transition-colors duration-200 bg-white/70 flex-1 flex flex-col justify-center ${resumeFile ? 'border-blue-500 ring-2 ring-blue-200' : 'border-gray-200 hover:border-blue-400'}`}> 
                <div className="flex flex-col items-center justify-center flex-1">
                  <input
                    type="file"
                    accept=".pdf,.docx,.txt"
                    className="hidden"
                    id="resume-upload"
                    onChange={handleResumeChange}
                  />
                  <label htmlFor="resume-upload" className="cursor-pointer block text-sm font-semibold text-blue-700 mb-2 hover:text-blue-900 transition-colors">
                    <span className="inline-flex items-center">
                      <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                      </svg>
                      Upload Resume File
                    </span>
                  </label>
                  <div className="text-xs text-gray-500 mb-1">PDF, DOCX, or TXT up to 10MB</div>
                  {resumeFile && (
                    <div className="flex items-center space-x-2 text-sm text-green-600 mt-1">
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span className="truncate">{resumeFile.name}</span>
                    </div>
                  )}
                </div>
                <p className="text-xs text-blue-500 mt-3">Please upload your resume file to begin analysis.</p>
              </div>
            </div>
          </div>
          {/* Job Description Input */}
          <div className="flex-1 flex flex-col min-h-[420px] glass border border-purple-200 shadow-xl rounded-2xl p-8 transition-all duration-300 hover:shadow-2xl bg-gradient-to-br from-white/80 to-purple-50/60 backdrop-blur-md">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-blue-500 rounded-xl flex items-center justify-center shadow-md">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2-2v2m8 0V6a2 2 0 012 2v6a2 2 0 01-2 2H8a2 2 0 01-2-2V8a2 2 0 012-2V6" />
                </svg>
              </div>
              <h2 className="text-lg font-bold text-gray-900 tracking-tight">Job Description</h2>
            </div>
            <div className="flex-1 flex flex-col">
              <textarea
                className="w-full border border-purple-100 rounded-lg px-3 py-2 focus:ring-2 focus:ring-purple-400 focus:border-transparent resize-none bg-white/80 shadow-sm flex-1 min-h-[180px]"
                rows={10}
                placeholder="Paste the job description here to analyze resume compatibility..."
                value={jdText}
                onChange={handleJdTextChange}
              />
            </div>
          </div>
        </div>

        {/* Analyze Button */}
        <div className="mt-6 text-center">
          <button
            onClick={handleMatch}
            disabled={loading || !resumePreview || !jdText.trim()}
            className="inline-flex items-center px-6 py-2 border border-transparent text-sm font-medium rounded-lg text-white bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover:shadow-xl"
          >
            {loading ? (
              <>
                <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Analyzing...
              </>
            ) : (
              <>
                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
                Analyze Resume
              </>
            )}
          </button>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <div className="flex">
              <div className="flex-shrink-0">
                <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293-1.293a1 1 0 00-1.414-1.414L10 10l-1.293-1.293a1 1 0 00-1.414 0z" clipRule="evenodd" />
                </svg>
              </div>
              <div className="ml-3">
                <p className="text-sm text-red-800">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Results Section */}
        {matchResults && (
          <div className="space-y-6">
            {/* Score Card */}
            <div className={`bg-white rounded-lg shadow-sm border-2 p-6 ${getScoreBgColor(matchResults.score)}`}>
              <div className="text-center">
                <h2 className="text-xl font-bold text-gray-900 mb-2">ATS Match Score</h2>
                <div className={`text-5xl font-bold ${getScoreColor(matchResults.score)} mb-3`}>
                  {matchResults.score}%
                </div>
                <div className="text-sm text-gray-600">
                  {matchResults.score >= 80 ? 'Excellent Match!' : 
                   matchResults.score >= 60 ? 'Good Match' : 
                   matchResults.score >= 40 ? 'Fair Match' : 'Needs Improvement'}
                </div>
              </div>
            </div>

            {/* AI Breakdown */}
            {matchResults.breakdown && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 text-center">📊 AI Analysis Breakdown</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <div className="text-2xl font-bold text-blue-600 mb-1">
                      {Math.round(matchResults.breakdown.skills_match)}%
                    </div>
                    <div className="text-sm font-medium text-blue-800">Skills Match</div>
                    <div className="text-xs text-blue-600 mt-1">Entity extraction</div>
                  </div>
                  <div className="text-center p-4 bg-green-50 rounded-lg border border-green-200">
                    <div className="text-2xl font-bold text-green-600 mb-1">
                      {Math.round(matchResults.breakdown.experience_relevance)}%
                    </div>
                    <div className="text-sm font-medium text-green-800">Experience Relevance</div>
                    <div className="text-xs text-green-600 mt-1">Keyphrase analysis</div>
                  </div>
                  <div className="text-center p-4 bg-purple-50 rounded-lg border border-purple-200">
                    <div className="text-2xl font-bold text-purple-600 mb-1">
                      {Math.round(matchResults.breakdown.phrasing_match)}%
                    </div>
                    <div className="text-sm font-medium text-purple-800">Phrasing Match</div>
                    <div className="text-xs text-purple-600 mt-1">Semantic similarity</div>
                  </div>
                </div>
                <div className="mt-4 text-center">
                  <p className="text-xs text-gray-500">
                    Powered by Hugging Face AI Models
                  </p>
                </div>
              </div>
            )}

            {/* Skills Analysis */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                <h3 className="text-base font-semibold text-gray-900 mb-3 flex items-center">
                  <svg className="w-4 h-4 text-green-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                  Matching Skills ({matchResults.matchingSkills.length})
                </h3>
                <div className="space-y-2">
                  {matchResults.matchingSkills.length > 0 ? (
                    <div className="flex flex-wrap gap-1">
                      {matchResults.matchingSkills.map((skill: string, index: number) => (
                        <span key={index} className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          {skill}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">No matching skills found</p>
                  )}
                </div>
              </div>

              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                <h3 className="text-base font-semibold text-gray-900 mb-3 flex items-center">
                  <svg className="w-4 h-4 text-red-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                  </svg>
                  Missing Skills ({matchResults.missingSkills.length})
                </h3>
                <div className="space-y-2">
                  {matchResults.missingSkills.length > 0 ? (
                    <div className="flex flex-wrap gap-1">
                      {matchResults.missingSkills.map((skill: string, index: number) => (
                        <span key={index} className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800">
                          {skill}
                        </span>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">No missing skills</p>
                  )}
                </div>
              </div>
            </div>

            {/* Section Analysis */}
            {matchResults.sectionAnalysis && Object.keys(matchResults.sectionAnalysis).length > 0 && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                <h3 className="text-base font-semibold text-gray-900 mb-3 flex items-center">
                  <svg className="w-4 h-4 text-indigo-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clipRule="evenodd" />
                  </svg>
                  Section-by-Section Analysis
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Object.entries(matchResults.sectionAnalysis).map(([sectionName, sectionData]: [string, any]) => (
                    <div key={sectionName} className="border border-gray-200 rounded-lg p-3">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="text-sm font-medium text-gray-900 capitalize">
                          {sectionName.replace(/([A-Z])/g, ' $1').trim()}
                        </h4>
                        <div className={`text-lg font-bold ${sectionData.score >= 70 ? 'text-green-600' : sectionData.score >= 50 ? 'text-yellow-600' : 'text-red-600'}`}>
                          {Math.round(sectionData.score)}%
                        </div>
                      </div>
                      
                      {sectionData.bullet_count && (
                        <div className="text-xs text-gray-500 mb-2">
                          {sectionData.bullet_count} bullets • Avg: {Math.round(sectionData.average_bullet_score)}%
                        </div>
                      )}
                      
                      <div className="text-xs text-gray-500 mb-2">
                        Coverage: {Math.round(sectionData.coverage)}%
                      </div>
                      
                      {sectionData.matched_skills && sectionData.matched_skills.length > 0 && (
                        <div className="mb-2">
                          <div className="text-xs font-medium text-green-700 mb-1">Matched Skills:</div>
                          <div className="flex flex-wrap gap-1">
                            {sectionData.matched_skills.slice(0, 3).map((skill: string, index: number) => (
                              <span key={index} className="inline-flex items-center px-1 py-0.5 rounded text-xs bg-green-100 text-green-800">
                                {skill}
                              </span>
                            ))}
                            {sectionData.matched_skills.length > 3 && (
                              <span className="text-xs text-gray-500">+{sectionData.matched_skills.length - 3} more</span>
                            )}
                          </div>
                        </div>
                      )}
                      
                      {sectionData.missing_skills && sectionData.missing_skills.length > 0 && (
                        <div className="mb-2">
                          <div className="text-xs font-medium text-red-700 mb-1">Missing Skills:</div>
                          <div className="flex flex-wrap gap-1">
                            {sectionData.missing_skills.slice(0, 2).map((skill: string, index: number) => (
                              <span key={index} className="inline-flex items-center px-1 py-0.5 rounded text-xs bg-red-100 text-red-800">
                                {skill}
                              </span>
                            ))}
                            {sectionData.missing_skills.length > 2 && (
                              <span className="text-xs text-gray-500">+{sectionData.missing_skills.length - 2} more</span>
                            )}
                          </div>
                        </div>
                      )}
                      
                      {sectionData.recommendations && sectionData.recommendations.length > 0 && (
                        <div>
                          <div className="text-xs font-medium text-blue-700 mb-1">Recommendations:</div>
                          <ul className="text-xs text-gray-600 space-y-1">
                            {sectionData.recommendations.slice(0, 2).map((rec: string, index: number) => (
                              <li key={index} className="flex items-start">
                                <span className="text-blue-500 mr-1 mt-0.5">•</span>
                                <span className="leading-tight">{rec}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Recommendations */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
              <h3 className="text-base font-semibold text-gray-900 mb-3 flex items-center">
                <svg className="w-4 h-4 text-blue-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                </svg>
                Recommendations
              </h3>
              <ul className="space-y-1">
                {matchResults.recommendations.map((rec: string, index: number) => (
                  <li key={index} className="flex items-start text-sm text-gray-700">
                    <span className="text-blue-500 mr-2 mt-1">•</span>
                    {rec}
                  </li>
                ))}
              </ul>
            </div>

            {/* Action Buttons */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
              <h3 className="text-base font-semibold text-gray-900 mb-3">AI-Powered Actions</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
                <button
                  onClick={handleRewrite}
                  disabled={rewriting || !resumePreview || !jdText.trim()}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-purple-300 hover:bg-purple-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-purple-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {rewriting ? 'Rewriting...' : 'Rewrite Resume'}
                  </span>
                </button>

                <button
                  onClick={handleGenerateFeedback}
                  disabled={feedbackLoading || !resumePreview || !jdText.trim() || !matchResults}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-blue-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {feedbackLoading ? 'Analyzing...' : 'Get Feedback'}
                  </span>
                </button>

                <button
                  onClick={handleGenerateLatex}
                  disabled={latexLoading || !resumePreview || !jdText.trim()}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-indigo-300 hover:bg-indigo-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-indigo-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {latexLoading ? 'Generating...' : 'Generate LaTeX'}
                  </span>
                </button>

                <button
                  onClick={handleGenerateCover}
                  disabled={coverLoading || !resumePreview || !jdText.trim()}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-orange-300 hover:bg-orange-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-orange-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {coverLoading ? 'Generating...' : 'Cover Letter'}
                  </span>
                </button>

                <button
                  onClick={handleBulkCompare}
                  disabled={bulkLoading || !resumePreview || !jdText.trim()}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-teal-300 hover:bg-teal-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-teal-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {bulkLoading ? 'Comparing...' : 'Bulk Compare'}
                  </span>
                </button>

                {rewrittenBullets.length > 0 && (
                  <button
                    onClick={handleDownloadPDF}
                    disabled={pdfLoading}
                    className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-green-300 hover:bg-green-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <svg className="w-6 h-6 text-green-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    <span className="text-xs font-medium text-gray-900 text-center">
                      {pdfLoading ? 'Generating...' : 'Download PDF'}
                    </span>
                  </button>
                )}

                <button
                  onClick={handleDownloadPDF}
                  disabled={pdfLoading || !resumePreview || !jdText.trim()}
                  className="flex flex-col items-center p-3 border border-gray-200 rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <svg className="w-6 h-6 text-blue-600 mb-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span className="text-xs font-medium text-gray-900 text-center">
                    {pdfLoading ? 'Generating...' : 'Section Analysis PDF'}
                  </span>
                </button>
              </div>
            </div>

            {/* Version Management */}
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
              <h3 className="text-base font-semibold text-gray-900 mb-3">Version Management</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <input
                    type="text"
                    placeholder="Version name"
                    value={versionName}
                    onChange={(e) => setVersionName(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <textarea
                    placeholder="Notes (optional)"
                    value={versionNotes}
                    onChange={(e) => setVersionNotes(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                    rows={2}
                  />
                  <button
                    onClick={handleSaveVersion}
                    disabled={savingVersion || !resumePreview || !jdText.trim() || !versionName.trim()}
                    className="w-full px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {savingVersion ? 'Saving...' : 'Save Version'}
                  </button>
                </div>
                <div className="flex items-center">
                  <button
                    onClick={handleLoadVersions}
                    className="px-4 py-2 bg-gray-600 text-white rounded-md text-sm font-medium hover:bg-gray-700"
                  >
                    Load Versions
                  </button>
                </div>
              </div>
            </div>

            {/* Rewritten Bullets */}
            {rewrittenBullets.length > 0 && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
                <h3 className="text-base font-semibold text-gray-900 mb-3 flex items-center">
                  <svg className="w-4 h-4 text-purple-600 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clipRule="evenodd" />
                  </svg>
                  AI-Rewritten Resume Bullets
                </h3>
                <div className="space-y-3">
                  {rewrittenBullets.map((b, i) => (
                    <div key={i} className="border border-gray-200 rounded-lg p-3 bg-gray-50">
                      <div className="text-xs font-medium text-gray-500 mb-1">Original:</div>
                      <div className="text-gray-700 mb-2 text-sm">{b.original}</div>
                      <div className="text-xs font-medium text-gray-500 mb-1">AI Enhanced:</div>
                      <div className="text-purple-800 font-medium text-sm">{b.rewritten}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Modals */}
        {showCover && coverLetter && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Generated Cover Letter</h3>
                <button onClick={() => setShowCover(false)} className="text-gray-400 hover:text-gray-600">
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="p-4 overflow-y-auto max-h-96">
                <textarea
                  className="w-full border border-gray-300 rounded-lg p-3 text-sm h-64 resize-none"
                  value={coverLetter}
                  readOnly
                />
              </div>
              <div className="flex gap-3 justify-end p-4 border-t border-gray-200">
                <button onClick={handleCopyCover} className="px-4 py-2 text-sm font-medium text-blue-600 hover:text-blue-700">
                  Copy
                </button>
                <button onClick={handleDownloadCover} className="px-4 py-2 text-sm font-medium text-green-600 hover:text-green-700">
                  Download
                </button>
              </div>
            </div>
          </div>
        )}

        {showLatex && latexContent && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">LaTeX Resume Source</h3>
                <button onClick={() => setShowLatex(false)} className="text-gray-400 hover:text-gray-600">
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="p-4">
                <p className="text-sm text-gray-600 mb-3 text-center">
                  Copy this LaTeX code and compile it with a LaTeX compiler to generate a professional PDF resume.
                </p>
                <textarea
                  className="w-full border border-gray-300 rounded-lg p-3 text-xs font-mono h-96 resize-none"
                  value={latexContent}
                  readOnly
                />
              </div>
              <div className="flex gap-3 justify-end p-4 border-t border-gray-200">
                <button onClick={handleCopyLatex} className="px-4 py-2 text-sm font-medium text-blue-600 hover:text-blue-700">
                  Copy
                </button>
                <button onClick={handleDownloadLatex} className="px-4 py-2 text-sm font-medium text-green-600 hover:text-green-700">
                  Download .tex
                </button>
                <button onClick={handleDownloadLatexPDF} disabled={latexPdfLoading} className="px-4 py-2 text-sm font-medium text-purple-600 hover:text-purple-700 disabled:opacity-50">
                  {latexPdfLoading ? 'Generating...' : 'Download PDF'}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Feedback Modal */}
        {showFeedback && feedback && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">AI Feedback & Recommendations</h3>
                <button onClick={() => setShowFeedback(false)} className="text-gray-400 hover:text-gray-600">
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
        </button>
              </div>
              <div className="p-4 overflow-y-auto max-h-[calc(90vh-120px)]">
                <div className="space-y-6">
                  {/* Overall Assessment */}
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h4 className="font-semibold text-blue-900 mb-2">Overall Assessment</h4>
                    <p className="text-blue-800">{feedback.overall_assessment}</p>
                  </div>

                  {/* Strengths & Weaknesses */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="bg-green-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-green-900 mb-2">Strengths</h4>
                      <ul className="text-green-800 space-y-1">
                        {feedback.strengths?.map((strength: string, index: number) => (
                          <li key={index} className="flex items-start">
                            <span className="text-green-600 mr-2 mt-1">✓</span>
                            {strength}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="bg-red-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-red-900 mb-2">Areas for Improvement</h4>
                      <ul className="text-red-800 space-y-1">
                        {feedback.weaknesses?.map((weakness: string, index: number) => (
                          <li key={index} className="flex items-start">
                            <span className="text-red-600 mr-2 mt-1">⚠</span>
                            {weakness}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Priority Improvements */}
                  {feedback.priority_improvements && (
                    <div className="bg-yellow-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-yellow-900 mb-2">Priority Improvements</h4>
                      <div className="space-y-3">
                        {feedback.priority_improvements.map((improvement: any, index: number) => (
                          <div key={index} className="border-l-4 border-yellow-500 pl-4">
                            <div className="flex items-center justify-between">
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                improvement.priority === 'high' ? 'bg-red-100 text-red-800' :
                                improvement.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                                'bg-green-100 text-green-800'
                              }`}>
                                {improvement.priority.toUpperCase()}
                              </span>
                              <span className="text-sm text-gray-600">{improvement.section}</span>
                            </div>
                            <p className="text-yellow-800 mt-1">{improvement.action}</p>
                            <p className="text-sm text-yellow-700 mt-1">Impact: {improvement.impact}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Skill Gaps */}
                  {feedback.skill_gaps && feedback.skill_gaps.length > 0 && (
                    <div className="bg-purple-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-purple-900 mb-2">Missing Skills</h4>
                      <div className="flex flex-wrap gap-2">
                        {feedback.skill_gaps.map((skill: string, index: number) => (
                          <span key={index} className="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Keywords to Add */}
                  {feedback.keywords_to_add && feedback.keywords_to_add.length > 0 && (
                    <div className="bg-indigo-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-indigo-900 mb-2">Keywords to Add</h4>
                      <div className="flex flex-wrap gap-2">
                        {feedback.keywords_to_add.map((keyword: string, index: number) => (
                          <span key={index} className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm">
                            {keyword}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Next Steps */}
                  {feedback.next_steps && (
                    <div className="bg-gray-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-gray-900 mb-2">Next Steps</h4>
                      <ol className="text-gray-800 space-y-2">
                        {feedback.next_steps.map((step: string, index: number) => (
                          <li key={index} className="flex items-start">
                            <span className="text-gray-600 mr-2 mt-1 font-medium">{index + 1}.</span>
                            {step}
                          </li>
                        ))}
                      </ol>
                    </div>
                  )}

                  {/* Estimated Improvement */}
                  {feedback.estimated_score_improvement && (
                    <div className="bg-emerald-50 p-4 rounded-lg">
                      <h4 className="font-semibold text-emerald-900 mb-2">Expected Improvement</h4>
                      <p className="text-emerald-800 text-lg font-medium">
                        Estimated ATS Score Improvement: {feedback.estimated_score_improvement}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Versions Modal */}
        {showVersions && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Saved Resume Versions</h3>
                <button onClick={() => setShowVersions(false)} className="text-gray-400 hover:text-gray-600">
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="p-4 overflow-y-auto max-h-[calc(90vh-120px)]">
                {versions.length === 0 ? (
                  <div className="text-center py-8 text-gray-500">
                    <svg className="w-12 h-12 mx-auto mb-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    <p>No saved versions yet. Save a version to see it here.</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {versions.map((version) => (
                      <div key={version.id} className="border border-gray-200 rounded-lg p-4">
                        <div className="flex justify-between items-start">
                          <div>
                            <h4 className="font-semibold text-gray-900">{version.name}</h4>
                            <p className="text-sm text-gray-500">{new Date(version.created_at).toLocaleString()}</p>
                            {version.user_notes && (
                              <p className="text-sm text-gray-600 mt-2">{version.user_notes}</p>
                            )}
                          </div>
                          <div className="text-right">
                            <div className={`text-lg font-bold ${getScoreColor(version.ats_score)}`}>
                              {version.ats_score}%
                            </div>
                            <div className="text-xs text-gray-500">ATS Score</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Bulk Compare Modal */}
        {showBulk && bulkResults && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-lg shadow-xl max-w-6xl w-full max-h-[90vh] overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Bulk Job Comparison Results</h3>
                <button onClick={() => setShowBulk(false)} className="text-gray-400 hover:text-gray-600">
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              <div className="p-4 overflow-y-auto max-h-[calc(90vh-120px)]">
                {/* Summary */}
                <div className="bg-blue-50 p-4 rounded-lg mb-6">
                  <h4 className="font-semibold text-blue-900 mb-2">Summary</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="text-blue-600 font-medium">Total Jobs:</span>
                      <span className="ml-2">{bulkResults.summary.total_jobs}</span>
                    </div>
                    <div>
                      <span className="text-blue-600 font-medium">Average Score:</span>
                      <span className="ml-2">{bulkResults.summary.average_score.toFixed(1)}%</span>
                    </div>
                    <div>
                      <span className="text-blue-600 font-medium">Best Match:</span>
                      <span className="ml-2">{bulkResults.summary.best_match_score.toFixed(1)}%</span>
                    </div>
                    <div>
                      <span className="text-blue-600 font-medium">Score Range:</span>
                      <span className="ml-2">{bulkResults.summary.score_range.toFixed(1)}%</span>
                    </div>
                  </div>
                </div>

                {/* Results */}
                <div className="space-y-4">
                  {bulkResults.results.map((result: any, index: number) => (
                    <div key={index} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex justify-between items-start mb-3">
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-900">Job {index + 1}</h4>
                          <p className="text-sm text-gray-600 mt-1">{result.jd_preview}</p>
                        </div>
                        <div className="text-right ml-4">
                          <div className={`text-2xl font-bold ${getScoreColor(result.ats_score)}`}>
                            {result.ats_score.toFixed(1)}%
                          </div>
                          <div className="text-xs text-gray-500">ATS Score</div>
                        </div>
                      </div>
                      
                      {/* Skills Analysis */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                        <div>
                          <h5 className="font-medium text-green-700 mb-1">Matching Skills ({result.matching_skills.length})</h5>
                          <div className="flex flex-wrap gap-1">
                            {result.matching_skills.slice(0, 5).map((skill: string, skillIndex: number) => (
                              <span key={skillIndex} className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">
                                {skill}
                              </span>
                            ))}
                            {result.matching_skills.length > 5 && (
                              <span className="text-xs text-gray-500">+{result.matching_skills.length - 5} more</span>
                            )}
                          </div>
                        </div>
                        <div>
                          <h5 className="font-medium text-red-700 mb-1">Missing Skills ({result.missing_skills.length})</h5>
                          <div className="flex flex-wrap gap-1">
                            {result.missing_skills.slice(0, 3).map((skill: string, skillIndex: number) => (
                              <span key={skillIndex} className="px-2 py-1 bg-red-100 text-red-800 rounded text-xs">
                                {skill}
                              </span>
                            ))}
                            {result.missing_skills.length > 3 && (
                              <span className="text-xs text-gray-500">+{result.missing_skills.length - 3} more</span>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
      <AuthModal open={authOpen} onClose={() => setAuthOpen(false)} />
    </div>
  );
}

export default App;
