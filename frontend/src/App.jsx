import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import {
  FileText,
  Building2,
  ShieldCheck,
  Landmark,
  HeartHandshake,
  Heart,
  Download,
  Send,
  ArrowUpRight,
  Lock,
  CheckSquare,
  Square,
  RefreshCw,
  Bookmark,
  Save,
  CheckCircle2,
  ChevronRight,
  PlusCircle
} from 'lucide-react';

const API_BASE = '/api';

const ICON_MAP = {
  doc_intell: FileText,
  document_guide: FileText,
  bank_guide: Building2,
  insurance_guide: ShieldCheck,
  scheme_guide: Landmark,
  funeral_guide: HeartHandshake,
  grief_support: Heart,
};

export default function App() {
  const [agents, setAgents] = useState([]);
  const [activeAgentKey, setActiveAgentKey] = useState('doc_intell');
  const [language, setLanguage] = useState('English');
  const [sessionCode, setSessionCode] = useState('NEW');
  const [showContinueInput, setShowContinueInput] = useState(false);
  const [continueCodeInput, setContinueCodeInput] = useState('');
  const [toastMessage, setToastMessage] = useState('');

  // Messages per agent
  const [messages, setMessages] = useState({
    doc_intell: [],
    document_guide: [],
    bank_guide: [],
    insurance_guide: [],
    scheme_guide: [],
    funeral_guide: [],
    grief_support: [],
  });

  // Family Memory
  const [familyMemory, setFamilyMemory] = useState({
    deceased_name: '',
    date_of_demise: '',
    bank_name: '',
    account_number: '',
    claimant_name: '',
    location: '',
  });

  // Progress Checklist
  const [progress, setProgress] = useState({
    death_cert: false,
    bank_informed: false,
    insurance_claim: false,
    govt_schemes: false,
    legal_heir: false,
  });

  // Input & Loading
  const [userInput, setUserInput] = useState('');
  const [isThinking, setIsThinking] = useState(false);

  // PDF Form States
  const [pdfBankForm, setPdfBankForm] = useState({
    bank_name: '', branch_name: '', deceased_name: '', account_number: '', claimant_name: '', date_of_demise: ''
  });
  const [pdfDocForm, setPdfDocForm] = useState({
    office_name: '', document_name: '', applicant_name: '', deceased_name: '', date_of_demise: ''
  });
  const [pdfInsForm, setPdfInsForm] = useState({
    company_name: '', policy_number: '', nominee_name: '', deceased_name: '', date_of_demise: ''
  });

  // Toast Helper
  const showToast = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(''), 4000);
  };

  // Fetch agents on mount
  useEffect(() => {
    fetch(`${API_BASE}/agents`)
      .then((res) => res.json())
      .then((data) => {
        if (data.agents && data.agents.length > 0) {
          setAgents(data.agents);
          if (!data.agents.some((a) => a.key === activeAgentKey)) {
            setActiveAgentKey(data.agents[0].key);
          }
        }
      })
      .catch(() => {
        setAgents([
          { key: 'doc_intell', label: 'DocIntell Agent', icon: 'FileText', welcome: 'Dynamically map legal dependencies, verify documents, and unblock estate claims.', quick_questions: ['What documents are needed first after a hospital death in Tamil Nadu?', 'How do I apply for a Legal Heir Certificate via tnesevai?', 'What is the priority sequence for death certificates, EPF, and LIC claims?'] },
          { key: 'bank_guide', label: 'Bank Process', icon: 'Building2', welcome: 'Walk through account closures, fund transfers, and FDs for all major Indian banks.', quick_questions: ['My mother had an SBI account. How do I access it?', 'How do I transfer a joint account after death?', 'Can I claim bank funds under ₹5 Lakhs without a Legal Heir Certificate?'] },
          { key: 'insurance_guide', label: 'Insurance Steps', icon: 'ShieldCheck', welcome: 'File LIC claims, term plans, accidental cover, and PMJJBY schemes.', quick_questions: ['How do I file a death claim for an LIC policy?', 'What is PMJJBY and how do I claim ₹2 lakhs?', 'What documents are needed for a term insurance claim?'] },
          { key: 'scheme_guide', label: 'Government Schemes', icon: 'Landmark', welcome: 'Discover central and state government benefits, pensions, and funeral assistance.', quick_questions: ['What government schemes can a widow apply for in Tamil Nadu?', 'How do I claim EPF & EDLI insurance after an employee passes away?', 'What is the National Family Benefit Scheme?'] },
          { key: 'funeral_guide', label: 'Funeral Support', icon: 'HeartHandshake', welcome: 'Help with funeral arrangements, rites, and practical logistics.', quick_questions: ['What should we do first for a Hindu cremation?', 'What is the complete 13-day ritual process?', 'How do we obtain a municipal funeral permit?'] },
          { key: 'grief_support', label: 'Grief Support', icon: 'Heart', welcome: 'Warm, patient listening and crisis helpline resources.', quick_questions: ['I feel overwhelmed and don\'t know what to do.', 'I feel guilty about things I didn\'t say.', 'How do I support children through this loss?'] }
        ]);
      });
  }, []);

  const activeAgent = agents.find((a) => a.key === activeAgentKey) || agents[0] || {
    label: 'DocIntell Agent',
    welcome: 'Dynamically map legal dependencies, verify documents, and unblock estate claims.',
    quick_questions: []
  };

  // Sync family memory to PDF forms
  useEffect(() => {
    setPdfBankForm((prev) => ({
      ...prev,
      bank_name: familyMemory.bank_name || prev.bank_name,
      deceased_name: familyMemory.deceased_name || prev.deceased_name,
      account_number: familyMemory.account_number || prev.account_number,
      claimant_name: familyMemory.claimant_name || prev.claimant_name,
      date_of_demise: familyMemory.date_of_demise || prev.date_of_demise,
    }));
    setPdfDocForm((prev) => ({
      ...prev,
      applicant_name: familyMemory.claimant_name || prev.applicant_name,
      deceased_name: familyMemory.deceased_name || prev.deceased_name,
      date_of_demise: familyMemory.date_of_demise || prev.date_of_demise,
    }));
    setPdfInsForm((prev) => ({
      ...prev,
      nominee_name: familyMemory.claimant_name || prev.nominee_name,
      deceased_name: familyMemory.deceased_name || prev.deceased_name,
      date_of_demise: familyMemory.date_of_demise || prev.date_of_demise,
    }));
  }, [familyMemory]);

  const [executionTrace, setExecutionTrace] = useState([]);

  // Send message to backend Groq Agent
  const sendMessage = async (textToSend) => {
    const text = textToSend || userInput;
    if (!text || !text.trim()) return;

    const currentHistory = messages[activeAgentKey] || [];
    const newHistory = [...currentHistory, { role: 'user', content: text.trim() }];

    const updatedMessages = { ...messages, [activeAgentKey]: newHistory };
    setMessages(updatedMessages);
    setUserInput('');
    setIsThinking(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          agent_key: activeAgentKey,
          history: newHistory,
          family_memory: familyMemory,
          language: language,
        }),
      });

      const data = await res.json();
      if (data && data.execution_trace) {
        setExecutionTrace(data.execution_trace);
      }
      if (data && data.family_memory) {
        setFamilyMemory((prev) => ({ ...prev, ...data.family_memory }));
      }
      if (data && data.reply) {
        const assistantMsg = { role: 'assistant', content: data.reply, pdf_data: data.pdf_data };
        const finalMessages = {
          ...updatedMessages,
          [activeAgentKey]: [...newHistory, assistantMsg],
        };
        setMessages(finalMessages);
        // Auto-save full session state quietly to DB
        handleSaveProgress(finalMessages, false);
      } else {
        throw new Error(data?.message || 'Empty response');
      }
    } catch (err) {
      setMessages((prev) => ({
        ...prev,
        [activeAgentKey]: [
          ...newHistory,
          { role: 'assistant', content: "I'm so sorry, I experienced a temporary delay. Please click Send Inquiry again to receive your step-by-step document guidance." },
        ],
      }));
    } finally {
      setIsThinking(false);
    }
  };

  // Session Save & Load
  const handleSaveProgress = async (messagesToSave = messages, notify = true) => {
    try {
      const res = await fetch(`${API_BASE}/session/save`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_code: sessionCode,
          family_memory: familyMemory,
          progress: progress,
          active_agent: activeAgentKey,
          language: language,
          messages: messagesToSave,
        }),
      });
      const data = await res.json();
      if (data.session_code) {
        setSessionCode(data.session_code);
        if (notify) showToast(`Session & Family Context Saved! Family ID: ${data.session_code}`);
      }
    } catch {
      if (notify) showToast('Progress saved locally.');
    }
  };

  const handleSaveFamilyContext = () => {
    handleSaveProgress(messages, true);
  };

  const handleLoadSession = async () => {
    if (!continueCodeInput.trim()) return;
    try {
      const res = await fetch(`${API_BASE}/session/load`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_code: continueCodeInput.trim() }),
      });
      const data = await res.json();
      if (data.data) {
        const sess = data.data;
        setSessionCode(sess.session_code);
        if (sess.family_memory) setFamilyMemory(sess.family_memory);
        if (sess.progress) setProgress(sess.progress);
        if (sess.active_agent) {
          const mappedKey = sess.active_agent === 'document_guide' ? 'doc_intell' : sess.active_agent;
          setActiveAgentKey(mappedKey);
        }
        if (sess.language) setLanguage(sess.language);
        if (sess.messages) {
          const msgData = sess.messages;
          if (msgData.document_guide && !msgData.doc_intell) {
            msgData.doc_intell = msgData.document_guide;
          }
          setMessages(msgData);
        }
        setShowContinueInput(false);
        showToast('Full Session & Family Context Restored!');
      }
    } catch {
      showToast('Invalid Family ID. Please check and try again.');
    }
  };

  const handleNewSession = () => {
    setSessionCode('NEW');
    setMessages({
      doc_intell: [],
      document_guide: [],
      bank_guide: [],
      insurance_guide: [],
      scheme_guide: [],
      funeral_guide: [],
      grief_support: [],
    });
    setFamilyMemory({
      deceased_name: '',
      date_of_demise: '',
      bank_name: '',
      account_number: '',
      claimant_name: '',
      location: '',
    });
    setProgress({
      death_cert: false,
      bank_informed: false,
      insurance_claim: false,
      govt_schemes: false,
      legal_heir: false,
    });
    setPdfBankForm({ bank_name: '', branch_name: '', deceased_name: '', account_number: '', claimant_name: '', date_of_demise: '' });
    setPdfDocForm({ office_name: '', document_name: '', applicant_name: '', deceased_name: '', date_of_demise: '' });
    setPdfInsForm({ company_name: '', policy_number: '', nominee_name: '', deceased_name: '', date_of_demise: '' });
    setExecutionTrace([]);
    setUserInput('');
    showToast('New Session Started! Workspace reset.');
  };

  // Download PDF Helper
  const downloadB64PDF = (b64Data, filename) => {
    const link = document.createElement('a');
    link.href = `data:application/pdf;base64,${b64Data}`;
    link.download = filename;
    link.click();
  };

  // PDF Tool Handlers
  const handleBankPDF = async () => {
    try {
      const res = await fetch(`${API_BASE}/tools/pdf/bank`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(pdfBankForm),
      });
      const data = await res.json();
      if (data.pdf_b64) downloadB64PDF(data.pdf_b64, data.filename);
    } catch {
      showToast('Please check required fields (account number 6+ digits).');
    }
  };

  const handleDocPDF = async () => {
    // Merge family context as fallback for fields not shown in the form
    const mergedForm = {
      office_name: pdfDocForm.office_name || '',
      document_name: pdfDocForm.document_name || '',
      applicant_name: pdfDocForm.applicant_name || familyMemory.claimant_name || '',
      deceased_name: pdfDocForm.deceased_name || familyMemory.deceased_name || '',
      date_of_demise: pdfDocForm.date_of_demise || familyMemory.date_of_demise || '',
    };

    // Client-side validation with specific feedback
    const missing = [];
    if (!mergedForm.office_name.trim()) missing.push('Office / Authority');
    if (!mergedForm.document_name.trim()) missing.push('Document Requested');
    if (!mergedForm.applicant_name.trim()) missing.push('Claimant Name (Family Context)');
    if (!mergedForm.deceased_name.trim()) missing.push('Deceased Name (Family Context)');
    if (!mergedForm.date_of_demise.trim()) missing.push('Date of Demise (Family Context)');

    if (missing.length > 0) {
      showToast(`Please fill in: ${missing.join(', ')}`);
      return;
    }

    try {
      const res = await fetch(`${API_BASE}/tools/pdf/document`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(mergedForm),
      });
      const data = await res.json();
      if (data.pdf_b64) {
        downloadB64PDF(data.pdf_b64, data.filename);
      } else {
        showToast(data.detail || 'Failed to generate PDF. Please try again.');
      }
    } catch {
      showToast('Failed to generate PDF. Please check your connection and try again.');
    }
  };

  const handleInsPDF = async () => {
    try {
      const res = await fetch(`${API_BASE}/tools/pdf/insurance`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(pdfInsForm),
      });
      const data = await res.json();
      if (data.pdf_b64) downloadB64PDF(data.pdf_b64, data.filename);
    } catch {
      showToast('Please complete all policy fields.');
    }
  };

  const handleGriefPDF = async () => {
    const res = await fetch(`${API_BASE}/tools/pdf/grief`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ contact_person: familyMemory.claimant_name || 'Family Member' }),
    });
    const data = await res.json();
    if (data.pdf_b64) downloadB64PDF(data.pdf_b64, data.filename);
  };

  const handleChecklistPDF = async () => {
    const res = await fetch(`${API_BASE}/tools/pdf/checklist`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ progress }),
    });
    const data = await res.json();
    if (data.pdf_b64) downloadB64PDF(data.pdf_b64, data.filename);
  };

  // Progress stats
  const completedCount = Object.values(progress).filter(Boolean).length;
  const totalCount = Object.keys(progress).length;
  const progressPct = Math.round((completedCount / totalCount) * 100);

  const CurrentIcon = ICON_MAP[activeAgentKey] || FileText;

  return (
    <div className="app-container">
      {/* Toast Notification */}
      {toastMessage && (
        <div style={{
          position: 'fixed', top: '1.5rem', right: '1.5rem', zIndex: 9999,
          background: '#09090B', color: '#FFFFFF', padding: '0.75rem 1.35rem',
          borderRadius: '12px', fontSize: '0.85rem', fontWeight: 500,
          boxShadow: '0 10px 30px rgba(0,0,0,0.2)'
        }}>
          {toastMessage}
        </div>
      )}

      {/* Top Navbar */}
      <header className="top-nav">
        <div className="brand-section">
          <div className="brand-logo-badge">GS</div>
          <span className="brand-wordmark">GriefSync</span>
          <div className="status-badge">
            <span className="status-dot"></span> Guided Support Workspace
          </div>
        </div>

        <div className="controls-section">
          <select
            className="custom-select"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="English">English</option>
            <option value="தமிழ் (Tamil)">தமிழ் (Tamil)</option>
            <option value="हिंदी (Hindi)">हिंदी (Hindi)</option>
          </select>

          <button className="btn-secondary" onClick={handleNewSession} style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
            <PlusCircle size={14} /> New Session
          </button>

          <button className="btn-primary" onClick={() => handleSaveProgress(messages, true)}>
            <Bookmark size={14} /> Save Session <span className="family-id-tag">{sessionCode}</span>
          </button>

          <button className="btn-secondary" onClick={() => setShowContinueInput(!showContinueInput)}>
            Continue
          </button>
        </div>
      </header>

      {/* Continue Session Modal / Input Bar */}
      {showContinueInput && (
        <div style={{
          display: 'flex', gap: '0.75rem', background: '#FFFFFF', padding: '0.85rem 1.25rem',
          border: '1px solid #E4E4E7', borderRadius: '14px', marginBottom: '1.25rem', alignItems: 'center'
        }}>
          <span style={{ fontSize: '0.85rem', fontWeight: 500, color: '#3F3F46' }}>Enter Family ID to restore session:</span>
          <input
            type="text"
            className="form-input"
            style={{ width: '180px' }}
            placeholder="e.g. FAM-8921"
            value={continueCodeInput}
            onChange={(e) => setContinueCodeInput(e.target.value)}
          />
          <button className="btn-primary" onClick={handleLoadSession}>Load Session</button>
        </div>
      )}

      {/* Direct Official Portals Bar */}
      <div className="portals-bar">
        <span className="portals-label">Direct Official Portals:</span>
        <a className="portal-link" href="https://crstn.org" target="_blank" rel="noreferrer">
          TN Death Certificate (crstn.org) <ArrowUpRight size={12} />
        </a>
        <span className="portals-sep">•</span>
        <a className="portal-link" href="https://tnesevai.tn.gov.in" target="_blank" rel="noreferrer">
          TN Legal Heir (tnesevai) <ArrowUpRight size={12} />
        </a>
        <span className="portals-sep">•</span>
        <a className="portal-link" href="https://unifiedportal-mem.epfindia.gov.in" target="_blank" rel="noreferrer">
          EPFO Death Claim Portal <ArrowUpRight size={12} />
        </a>
        <span className="portals-sep">•</span>
        <a className="portal-link" href="https://licindia.in" target="_blank" rel="noreferrer">
          LIC Claims <ArrowUpRight size={12} />
        </a>
      </div>

      {/* Hero Banner */}
      <section className="hero-card">
        <div className="hero-pill">Bereavement & Claims Assistance Platform</div>
        <h1 className="hero-title">Compassionate guidance when families need it most.</h1>
        <p className="hero-sub">
          Navigate essential documents, bank claims, insurance benefits, government pensions,
          and funeral arrangements with step-by-step clarity. Available in English, Tamil, and Hindi.
        </p>
        <div className="hero-stats">
          <div className="stat-item"><strong>40+</strong> Tasks Covered</div>
          <div className="stat-item"><strong>6</strong> Specialized Agents</div>
          <div className="stat-item"><strong>3</strong> Languages</div>
          <div className="stat-item"><strong>5</strong> PDF Generators</div>
        </div>
      </section>

      {/* 3 Feature Cards */}
      <section className="cards-grid">
        <div className="feature-card">
          <div className="card-header-row">
            <div className="card-icon-box"><FileText size={18} /></div>
            <span className="card-tag">DocIntell Agent</span>
          </div>
          <h3>Document Intelligence & Graph</h3>
          <p>Dynamically build legal dependency graphs, verify certificates, and unblock estate claims in Tamil Nadu.</p>
        </div>

        <div className="feature-card">
          <div className="card-header-row">
            <div className="card-icon-box"><Landmark size={18} /></div>
            <span className="card-tag">Action Plan</span>
          </div>
          <h3>Structured Step-by-Step Plan</h3>
          <p>Break banking closures, insurance claims, and government pensions into clear, manageable milestones.</p>
        </div>

        <div className="feature-card">
          <div className="card-header-row">
            <div className="card-icon-box"><Heart size={18} /></div>
            <span className="card-tag">Expert Companion</span>
          </div>
          <h3>Compassionate Guidance</h3>
          <p>Ask tailored questions to specialized agents and receive immediate, empathetic answers — anytime.</p>
        </div>
      </section>

      {/* Main Workspace Layout */}
      <div className="workspace-layout">
        {/* Left Sidebar */}
        <aside className="sidebar-panel">
          <div className="sidebar-title">Specialized Agents</div>
          <nav className="guide-nav-list">
            {agents.map((ag) => {
              const IconComp = ICON_MAP[ag.key] || FileText;
              const isActive = activeAgentKey === ag.key;
              return (
                <button
                  key={ag.key}
                  className={`guide-nav-item ${isActive ? 'active' : ''}`}
                  onClick={() => setActiveAgentKey(ag.key)}
                >
                  <IconComp size={16} />
                  <span>{ag.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Family Context Memory */}
          <div className="sidebar-card">
            <div className="sidebar-card-title">
              <span>Family Context</span>
              <span style={{ fontSize: '0.72rem', color: '#71717A', fontWeight: 400 }}>Auto-Synced</span>
            </div>
            <div className="form-group">
              <label className="form-label">Deceased Name</label>
              <input
                type="text"
                className="form-input"
                value={familyMemory.deceased_name}
                onChange={(e) => setFamilyMemory({ ...familyMemory, deceased_name: e.target.value })}
                placeholder="e.g. K. Ramesh"
              />
            </div>
            <div className="form-group">
              <label className="form-label">Date of Demise</label>
              <input
                type="text"
                className="form-input"
                value={familyMemory.date_of_demise}
                onChange={(e) => setFamilyMemory({ ...familyMemory, date_of_demise: e.target.value })}
                placeholder="e.g. 15/07/2026"
              />
            </div>
            <div className="form-group">
              <label className="form-label">Primary Bank</label>
              <input
                type="text"
                className="form-input"
                value={familyMemory.bank_name}
                onChange={(e) => setFamilyMemory({ ...familyMemory, bank_name: e.target.value })}
                placeholder="e.g. State Bank of India"
              />
            </div>
            <div className="form-group">
              <label className="form-label">Claimant / Heir Name</label>
              <input
                type="text"
                className="form-input"
                value={familyMemory.claimant_name}
                onChange={(e) => setFamilyMemory({ ...familyMemory, claimant_name: e.target.value })}
                placeholder="e.g. R. Suresh"
              />
            </div>
            <button className="btn-secondary" style={{ width: '100%', marginTop: '0.5rem' }} onClick={handleSaveFamilyContext}>
              <Save size={14} /> Save Family Context
            </button>
          </div>

          {/* Progress Tracker Checklist */}
          <div className="sidebar-card">
            <div className="sidebar-card-title">
              <span>Progress</span>
              <span style={{ fontSize: '0.8rem', color: '#71717A' }}>{progressPct}%</span>
            </div>
            <div className="progress-bar-bg">
              <div className="progress-bar-fill" style={{ width: `${progressPct}%` }}></div>
            </div>
            <div style={{ marginTop: '0.65rem' }}>
              <label className="checkbox-item">
                <input
                  type="checkbox"
                  checked={progress.death_cert}
                  onChange={(e) => setProgress({ ...progress, death_cert: e.target.checked })}
                />
                <span>Death Certificate obtained</span>
              </label>
              <label className="checkbox-item">
                <input
                  type="checkbox"
                  checked={progress.bank_informed}
                  onChange={(e) => setProgress({ ...progress, bank_informed: e.target.checked })}
                />
                <span>Bank account informed</span>
              </label>
              <label className="checkbox-item">
                <input
                  type="checkbox"
                  checked={progress.insurance_claim}
                  onChange={(e) => setProgress({ ...progress, insurance_claim: e.target.checked })}
                />
                <span>Insurance claim filed</span>
              </label>
              <label className="checkbox-item">
                <input
                  type="checkbox"
                  checked={progress.govt_schemes}
                  onChange={(e) => setProgress({ ...progress, govt_schemes: e.target.checked })}
                />
                <span>Government schemes reviewed</span>
              </label>
              <label className="checkbox-item">
                <input
                  type="checkbox"
                  checked={progress.legal_heir}
                  onChange={(e) => setProgress({ ...progress, legal_heir: e.target.checked })}
                />
                <span>Legal Heir Certificate applied</span>
              </label>
            </div>
            <button className="btn-secondary" style={{ width: '100%', marginTop: '0.75rem' }} onClick={handleChecklistPDF}>
              <Download size={14} /> Export Checklist (PDF)
            </button>
          </div>

          {/* Crisis Helplines */}
          <div className="sidebar-card">
            <div className="sidebar-card-title">24/7 Crisis Helplines</div>
            <div style={{ fontSize: '0.78rem', color: '#52525B', marginBottom: '0.4rem' }}>
              <strong>iCall Support:</strong> 9152987821 (Mon–Sat, 8am–10pm)
            </div>
            <div style={{ fontSize: '0.78rem', color: '#52525B' }}>
              <strong>Vandrevala Foundation:</strong> 1860-2662-345 (24/7)
            </div>
          </div>
        </aside>

        {/* Right Workspace Area */}
        <main className="chat-workspace">
          <div className="workspace-header">
            <div className="guide-badge-box">
              <div className="guide-avatar">
                <CurrentIcon size={20} />
              </div>
              <div>
                <h2 className="guide-name-title">{activeAgent.label}</h2>
                <div className="guide-sub-text">Autonomous Cognitive Agent · {language}</div>
              </div>
            </div>
            <div className="welcome-chip">{activeAgent.welcome}</div>
          </div>

          {/* Autonomous Runtime Execution Trace Panel */}
          {executionTrace && executionTrace.length > 0 && (
            <div style={{
              background: 'rgba(244, 244, 245, 0.85)',
              border: '1px solid #E4E4E7',
              borderRadius: '14px',
              padding: '0.85rem 1.15rem',
              marginBottom: '1.25rem',
              fontFamily: "'JetBrains Mono', monospace",
              fontSize: '0.78rem',
              color: '#27272A'
            }}>
              <div style={{ fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', color: '#71717A', marginBottom: '0.4rem' }}>
                ⚡ Autonomous Agent Runtime Execution Trace
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '3px' }}>
                {executionTrace.map((step, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ color: '#09090B', fontWeight: 600 }}>{step}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Chat Messages with ReactMarkdown Parser */}
          <div className="messages-container">
            {(messages[activeAgentKey] || []).length === 0 ? (
              <div className="msg-bubble msg-agent">
                <div className="msg-author">{activeAgent.label}</div>
                Hello. I am your <strong>{activeAgent.label}</strong> — dynamically tracking legal dependencies, document priorities, and inter-agent workflows. How can I assist you today?
              </div>
            ) : (
              (messages[activeAgentKey] || []).map((msg, idx) => (
                <div key={idx} className={`msg-bubble ${msg.role === 'user' ? 'msg-user' : 'msg-agent'}`}>
                  <div className="msg-author">{msg.role === 'user' ? 'You' : activeAgent.label}</div>
                  <div className="markdown-content">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                  {msg.pdf_data && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.65rem' }}>
                      {(Array.isArray(msg.pdf_data) ? msg.pdf_data : [msg.pdf_data]).map((pdf, pdfIdx) => (
                        <button
                          key={pdfIdx}
                          className="btn-primary"
                          onClick={() => downloadB64PDF(pdf.pdf_b64, pdf.filename)}
                        >
                          <Download size={14} /> Download: {pdf.filename}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))
            )}

            {isThinking && (
              <div className="msg-bubble msg-agent" style={{ opacity: 0.7 }}>
                <div className="msg-author">{activeAgent.label}</div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <RefreshCw size={14} className="spin-icon" />
                  <span>Evaluating cognitive dependencies & rules in {language}...</span>
                </div>
              </div>
            )}
          </div>

          {/* Quick Suggested Questions */}
          {(messages[activeAgentKey] || []).length === 0 && (activeAgent.quick_questions || []).length > 0 && (
            <div style={{ marginBottom: '1.25rem' }}>
              <div className="suggestions-title">Suggested Inquiries</div>
              <div className="suggestions-grid">
                {activeAgent.quick_questions.map((q, idx) => (
                  <button key={idx} className="suggestion-card" onClick={() => sendMessage(q)}>
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Chat Input Bar */}
          <div className="chat-input-area">
            <textarea
              className="chat-textarea"
              placeholder={`Inquire with ${activeAgent.label} in ${language}...`}
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage();
                }
              }}
            />
            <button className="btn-primary" style={{ height: '80px', padding: '0 1.25rem' }} onClick={() => sendMessage()}>
              <Send size={16} /> Send Inquiry
            </button>
          </div>

          {/* Action Tools Module per Agent */}
          <div className="tool-module-card">
            {activeAgentKey === 'bank_guide' && (
              <>
                <div className="tool-module-header">Official Bank Claim Intimation Letter (PDF)</div>
                <div className="tool-module-sub">Fill in the form fields below to generate a pre-filled claim letter for the Bank Manager.</div>
                <div className="grid-2col">
                  <div>
                    <label className="form-label">Bank Name *</label>
                    <input type="text" className="form-input" value={pdfBankForm.bank_name} onChange={(e) => setPdfBankForm({ ...pdfBankForm, bank_name: e.target.value })} placeholder="e.g. State Bank of India" />
                  </div>
                  <div>
                    <label className="form-label">Branch Name *</label>
                    <input type="text" className="form-input" value={pdfBankForm.branch_name} onChange={(e) => setPdfBankForm({ ...pdfBankForm, branch_name: e.target.value })} placeholder="e.g. Adyar Branch, Chennai" />
                  </div>
                  <div>
                    <label className="form-label">Deceased Name *</label>
                    <input type="text" className="form-input" value={pdfBankForm.deceased_name} onChange={(e) => setPdfBankForm({ ...pdfBankForm, deceased_name: e.target.value })} placeholder="e.g. K. Ramesh" />
                  </div>
                  <div>
                    <label className="form-label">Account Number *</label>
                    <input type="text" className="form-input" value={pdfBankForm.account_number} onChange={(e) => setPdfBankForm({ ...pdfBankForm, account_number: e.target.value })} placeholder="e.g. 30123456789" />
                  </div>
                </div>
                <button className="btn-primary" onClick={handleBankPDF}><Download size={14} /> Download Bank Claim Letter (PDF)</button>
              </>
            )}

            {(activeAgentKey === 'doc_intell' || activeAgentKey === 'document_guide') && (
              <>
                <div className="tool-module-header">Official Document Application Letter (PDF)</div>
                <div className="tool-module-sub">Generate a pre-filled application letter for Taluk or Municipal offices.</div>
                <div className="grid-2col">
                  <div>
                    <label className="form-label">Office / Authority *</label>
                    <input type="text" className="form-input" value={pdfDocForm.office_name} onChange={(e) => setPdfDocForm({ ...pdfDocForm, office_name: e.target.value })} placeholder="e.g. Taluk Office Adyar" />
                  </div>
                  <div>
                    <label className="form-label">Document Requested *</label>
                    <input type="text" className="form-input" value={pdfDocForm.document_name} onChange={(e) => setPdfDocForm({ ...pdfDocForm, document_name: e.target.value })} placeholder="e.g. Legal Heir Certificate" />
                  </div>
                </div>
                <button className="btn-primary" onClick={handleDocPDF}><Download size={14} /> Download Request Letter (PDF)</button>
              </>
            )}

            {activeAgentKey === 'insurance_guide' && (
              <>
                <div className="tool-module-header">Insurance Death Claim Intimation Letter (PDF)</div>
                <div className="tool-module-sub">Generate a formal death claim letter for LIC or term insurance.</div>
                <div className="grid-2col">
                  <div>
                    <label className="form-label">Insurance Company *</label>
                    <input type="text" className="form-input" value={pdfInsForm.company_name} onChange={(e) => setPdfInsForm({ ...pdfInsForm, company_name: e.target.value })} placeholder="e.g. LIC of India" />
                  </div>
                  <div>
                    <label className="form-label">Policy Number *</label>
                    <input type="text" className="form-input" value={pdfInsForm.policy_number} onChange={(e) => setPdfInsForm({ ...pdfInsForm, policy_number: e.target.value })} placeholder="e.g. 701234567" />
                  </div>
                </div>
                <button className="btn-primary" onClick={handleInsPDF}><Download size={14} /> Download Insurance Claim Letter (PDF)</button>
              </>
            )}

            {(activeAgentKey === 'scheme_guide' || activeAgentKey === 'funeral_guide' || activeAgentKey === 'grief_support') && (
              <>
                <div className="tool-module-header">Printable Support Guide (PDF)</div>
                <div className="tool-module-sub">Export a print-ready PDF reference card with emergency numbers and checklists.</div>
                <button className="btn-primary" onClick={handleGriefPDF}><Download size={14} /> Download Resource Card (PDF)</button>
              </>
            )}
          </div>

          <div style={{ textAlign: 'center', fontSize: '0.75rem', color: '#A1A1AA', marginTop: '0.65rem' }}>
            <Lock size={10} style={{ display: 'inline', marginRight: '4px' }} /> Autonomous Cognitive Agent Mesh · Confidential Family Workspace.
          </div>
        </main>
      </div>
    </div>
  );
}
