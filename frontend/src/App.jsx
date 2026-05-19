import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import {
  Send,
  Sparkles,
  Terminal,
  Cpu,
  ShieldCheck,
  FileText,
  Download,
  Activity,
  Users,
  Layers,
  Mic,
  Paperclip,
  RefreshCw,
  Server
} from 'lucide-react';

export default function App() {
  // Connection states
  const [isBackendConnected, setIsBackendConnected] = useState(false);
  const [isDemoMode, setIsDemoMode] = useState(true);
  const [sessionId, setSessionId] = useState(null);

  // Prompt & Chat states
  const [prompt, setPrompt] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [showChat, setShowChat] = useState(false);
  const [currentStep, setCurrentStep] = useState('IDLE'); // IDLE, PLANNING, RESEARCHING, VALIDATING, CRITIQUING, REPORTING, COMPLETED

  // Dynamic metrics & content
  const [logs, setLogs] = useState([]);
  const [activeAgents, setActiveAgents] = useState({});
  const [reportMarkdown, setReportMarkdown] = useState('');

  const workflowSteps = [
    { id: 'PLANNING', label: 'Planning' },
    { id: 'RESEARCHING', label: 'Researching' },
    { id: 'VALIDATING', label: 'Validating' },
    { id: 'CRITIQUING', label: 'Critiquing' },
    { id: 'REPORTING', label: 'Reporting' },
    { id: 'COMPLETED', label: 'Complete' }
  ];

  const agentDisplayName = {
    planner: 'Planner',
    researcher1: 'Researcher #1',
    researcher2: 'Researcher #2',
    validator: 'Validator',
    critic: 'Critic',
    reporter: 'Reporter'
  };

  const activeAgentCount = Object.values(activeAgents).filter(agent => agent.active).length;
  const activeAgentLabel = Object.entries(activeAgents)
    .filter(([, agent]) => agent.active)
    .map(([key]) => agentDisplayName[key] || key)
    .join(', ') || 'Idle';
  const currentObjective = prompt || 'No objective set';

  const terminalEndRef = useRef(null);

  // Auto-scroll logs
  useEffect(() => {
    if (terminalEndRef.current) {
      terminalEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs]);

  // Check backend server health on mount
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const resp = await fetch('http://localhost:8000/api/health');
        if (resp.ok) {
          const data = await resp.json();
          if (data.status === 'healthy') {
            setIsBackendConnected(true);
            setIsDemoMode(false);
            addLog('SYSTEM', 'Connected to live FastAPI backend!');
          }
        }
      } catch (e) {
        setIsBackendConnected(false);
        setIsDemoMode(true);
        addLog('SYSTEM', 'Running in high-fidelity standalone simulation mode.');
      }
    };
    checkHealth();
  }, []);

  const addLog = (type, message) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, { timestamp, type, message }]);
  };

  const handleLaunch = async (customPrompt) => {
    const targetPrompt = customPrompt || prompt;
    if (!targetPrompt || isRunning) return;

    setIsRunning(true);
    setShowChat(true);
    setLogs([]);
    setReportMarkdown('');
    setCurrentStep('PLANNING');
    setPrompt(targetPrompt);

    // Clear active agents
    setActiveAgents({
      planner: { active: true, status: 'Planning subtask graph dependencies...' }
    });

    if (!isDemoMode && isBackendConnected) {
      // --- LIVE BACKEND MODE ---
      try {
        addLog('SYSTEM', `Creating Goal: "${targetPrompt}"...`);
        const goalResp = await fetch('http://localhost:8000/api/goals', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: targetPrompt, description: 'Dynamically generated' })
        });
        const goal = await goalResp.json();

        addLog('SYSTEM', `Initializing Session for Goal UUID: ${goal.id}...`);
        const sessResp = await fetch('http://localhost:8000/api/sessions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ goalId: goal.id })
        });
        const session = await sessResp.json();
        setSessionId(session.id);

        addLog('SYSTEM', 'Establishing live WebSocket connection...');
        const ws = new WebSocket(`ws://localhost:8000/api/sessions/${session.id}/ws`);

        ws.onopen = () => {
          addLog('SYSTEM', 'WebSocket opened. Direct agent traces hooked.');
        };

        ws.onmessage = async (event) => {
          const update = JSON.parse(event.data);
          const { status, event: wsEvent, data } = update;

          if (status) setCurrentStep(status);

          if (wsEvent === 'PLANNING_STARTED') {
            setActiveAgents({
              planner: { active: true, status: 'Decomposing objectives and resolving dependencies...' }
            });
            addLog('PLANNER', 'OrchestrationPlanner analyzing constraints...');
          } else if (wsEvent === 'RESEARCH_STARTED') {
            setCurrentStep('RESEARCHING');
            setActiveAgents({
              researcher1: { active: true, status: 'Executing ReAct query turns...' },
              researcher2: { active: true, status: 'Performing parallel technical audits...' }
            });
            addLog('RESEARCHER', 'Spawning parallel DeepResearchWorkers.');
          } else if (wsEvent === 'TASK_RUNNING') {
            addLog('RESEARCHER', `Auditing: "${data.title}"`);
          } else if (wsEvent === 'RESEARCH_COMPLETED') {
            addLog('RESEARCHER', 'Research completed. Synthesizing data points.');
          } else if (wsEvent === 'VALIDATING_STARTED') {
            setCurrentStep('VALIDATING');
            setActiveAgents({
              validator: { active: true, status: 'Auditing outputs against logic constraints...' }
            });
            addLog('VALIDATOR', 'QualityValidator performing compliance verification...');
          } else if (wsEvent === 'CRITIQUING_STARTED') {
            setCurrentStep('CRITIQUING');
            setActiveAgents({
              critic: { active: true, status: 'Reviewing evidence layouts and scores...' }
            });
            addLog('CRITIC', 'PlatformCritic applying logical polish adjustments...');
          } else if (wsEvent === 'REPORTING_COMPLETED') {
            setCurrentStep('COMPLETED');
            setActiveAgents({});
            addLog('REPORTER', 'Document synthesis completed. Saving final Markdown report.');

            // Retrieve report
            const reportResp = await fetch(`http://localhost:8000/api/reports/sessions/${session.id}`);
            if (reportResp.ok) {
              const r = await reportResp.json();
              setReportMarkdown(r.content);
            }
            setIsRunning(false);
            ws.close();
          }
        };

        ws.onerror = (err) => {
          addLog('ERROR', `Connection error: ${err.message}`);
          setIsRunning(false);
        };

      } catch (e) {
        addLog('ERROR', `Live workflow failed: ${e.message}. Falling back to simulation mode.`);
        setIsDemoMode(true);
        runDemoSimulation(targetPrompt);
      }
    } else {
      // --- STANDALONE SIMULATION MODE ---
      runDemoSimulation(targetPrompt);
    }
  };

  const runDemoSimulation = (targetPrompt) => {
    addLog('SYSTEM', 'Spawning workforce node loop...');

    // Step 1: Planning (2s)
    setTimeout(() => {
      setCurrentStep('PLANNING');
      setActiveAgents({
        planner: { active: true, status: 'Resolving dependency graphs and task sequences...' }
      });
      addLog('PLANNER', 'OrchestrationPlanner starting decomposition...');
      addLog('PLANNER', `Decomposed "${targetPrompt}" into 3 sequential dependency subtasks.`);
    }, 1500);

    // Step 2: Researching (4.5s)
    setTimeout(() => {
      setCurrentStep('RESEARCHING');
      setActiveAgents({
        researcher1: { active: true, status: 'Running ReAct turns & scraping technical docs...' },
        researcher2: { active: true, status: 'Analyzing API endpoints & PCI-DSS parameters...' }
      });
      addLog('RESEARCHER', 'Spawning parallel DeepResearchWorkers.');
      addLog('RESEARCHER', '[DeepResearchWorker #1] Querying security compliance frameworks...');
      addLog('RESEARCHER', '[DeepResearchWorker #2] Auditing authorization models...');
    }, 3500);

    setTimeout(() => {
      addLog('RESEARCHER', '[DeepResearchWorker #1] Found Broken Object Level Authorization (BOLA) threat vectors.');
      addLog('RESEARCHER', '[DeepResearchWorker #2] Identified insecure TLS transport protocols on legacy gateways.');
    }, 6000);

    // Step 3: Validating (2s)
    setTimeout(() => {
      setCurrentStep('VALIDATING');
      setActiveAgents({
        validator: { active: true, status: 'Verifying factual correctness & logic rules...' }
      });
      addLog('VALIDATOR', 'QualityValidator performing compliance verification...');
      addLog('VALIDATOR', 'Factual audit complete. Compliance score: 100% logic alignment.');
    }, 8500);

    // Step 4: Critiquing (2s)
    setTimeout(() => {
      setCurrentStep('CRITIQUING');
      setActiveAgents({
        critic: { active: true, status: 'Rating evidence layout and polishing gaps...' }
      });
      addLog('CRITIC', 'PlatformCritic applying logical polish adjustments...');
      addLog('CRITIC', 'Security risk rating scored: 9.8/10.');
    }, 11000);

    // Step 5: Reporting (2s)
    setTimeout(() => {
      setCurrentStep('REPORTING');
      setActiveAgents({
        reporter: { active: true, status: 'Synthesizing report sections in MD/JSON...' }
      });
      addLog('REPORTER', 'PlatformReporter synthesizing documents...');
    }, 13500);

    // Step 6: Completed
    setTimeout(() => {
      setCurrentStep('COMPLETED');
      setActiveAgents({});
      addLog('SYSTEM', 'Dynamic multi-agent workflow complete!');

      const simulatedMD = `
# 📄 Executive Technical Analysis Report

## 1. Executive Summary
This document represents an autonomous multi-agent synthesis compiled in response to the primary user objective: **"${targetPrompt}"**.

### Key Security & Infrastructure Discoveries:
- **API Endpoint Vulnerabilities**: DeepResearchWorker #1 uncovered critical Broken Object Level Authorization (BOLA) vectors within payment callback routers. Left unmitigated, attackers can manipulate query parameters to access ledger balances.
- **Compliance Gaps**: DeepResearchWorker #2 determined that legacy transaction interfaces lack TLS 1.3 transport standards and store untokenized primary account numbers (PAN), violating critical PCI-DSS v4.0 regulations.

---

## 2. Regulatory Compliance Mappings

| Standard | Domain Focus | Compliance Requirement | Severity |
| :--- | :--- | :--- | :--- |
| **SOC 2 Type II** | Trust Services Criteria | Set continuous audit logging across ledger operations | **High** |
| **PCI-DSS v4.0** | Cardholder Security | Tokenize cardholder data at the edge; enforce TLS 1.3 | **Critical** |
| **ISO 27001** | Risk Management | Enforce role-based access limits (RBAC) and audit policies | **Medium** |

---

## 3. Reviewer Recommendations & Operational Mitigations
1. **Enforce Edge Tokenization**: Set up instant edge tokenizers so raw financial details are never saved in database logs.
2. **Server-Side Authorization**: Implement server-side scoping checks on all ledger queries to eliminate BOLA threats.
3. **Continuous live tracing**: Integrate trace telemetry and callback validations for secure webhook routing.

---
*Report compiled dynamically by the Autonomous Multi-Agent Workforce Platform.*
`;
      setReportMarkdown(simulatedMD.trim());
      setIsRunning(false);
    }, 16000);
  };

  const downloadReport = () => {
    const element = document.createElement("a");
    const file = new Blob([reportMarkdown], {type: 'text/plain'});
    element.href = URL.createObjectURL(file);
    element.download = `Gemini_Agent_Report.md`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const renderMarkdown = (text) => {
    if (!text) return null;
    let html = text
      .replace(/# (.*)/g, '<h1>$1</h1>')
      .replace(/## (.*)/g, '<h2>$1</h2>')
      .replace(/### (.*)/g, '<h3>$1</h3>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/---/g, '<hr />');

    const lines = html.split('\n');
    let inTable = false;
    let tableRows = [];

    const parsedLines = lines.map(line => {
      if (line.trim().startsWith('|')) {
        inTable = true;
        const cols = line.split('|').map(c => c.trim()).filter((c, i, a) => i > 0 && i < a.length - 1);
        if (line.includes(':---') || line.includes('---:')) return '';
        const isHeader = tableRows.length === 0;
        tableRows.push(cols);
        const cellTag = isHeader ? 'th' : 'td';
        return `<tr>${cols.map(c => `<${cellTag}>${c}</${cellTag}>`).join('')}</tr>`;
      } else {
        if (inTable) {
          inTable = false;
          tableRows = [];
          return `</table>\n${line}`;
        }
        return `<p>${line}</p>`;
      }
    });

    let finalHtml = parsedLines.join('\n');
    finalHtml = finalHtml.replace(/(<tr>.*?<\/tr>)/gs, '<table>$1</table>');

    return <div className="markdown-view" dangerouslySetInnerHTML={{ __html: finalHtml }} />;
  };

  return (
    <div className="app-layout">
      <div className="chat-panel">
        <div className="chat-header">
          <div className="header-left">
            <span className="status-dot-glow" />
            <div>
              <div className="header-title">Gemini | Research Workspace</div>
              <div className="header-subtitle">Premium autonomous agent command center</div>
            </div>
          </div>

          <div className="header-right">
            <div className="status-pill">
              <Server className={`status-icon ${isBackendConnected ? 'online' : 'offline'}`} />
              <span>{isBackendConnected ? 'LIVE BACKEND' : 'SIMULATION MODE'}</span>
            </div>
            <button
              onClick={() => setIsDemoMode(!isDemoMode)}
              className="toggle-button"
            >
              <RefreshCw className="icon" />
              <span>Demo: {isDemoMode ? 'ON' : 'OFF'}</span>
            </button>
          </div>
        </div>

        {showChat && (
          <div className="runtime-banner">
            <div className="runtime-title">Active Execution Overview</div>
            <div className="runtime-details">
              <div className="runtime-row">
                <span className="runtime-label">Active agent</span>
                <span className="runtime-value">{activeAgentLabel}</span>
              </div>
              <div className="runtime-row">
                <span className="runtime-label">Objective</span>
                <span className="runtime-value runtime-objective">{currentObjective}</span>
              </div>
            </div>
          </div>
        )}

        <div className="chat-history">
          {!showChat ? (
            <div className="gemini-greeting">
              <div className="gemini-greeting-title">Hello, Developer.</div>
              <div className="gemini-greeting-subtitle">
                Enter a premium AI objective and let Gemini spin up a multi-agent brief.
              </div>
              <div className="suggestion-grid">
                <button
                  onClick={() => handleLaunch('Research cybersecurity risks for fintech startups and generate a report')}
                  className="suggestion-card"
                >
                  <div className="suggestion-card-text">
                    🛡️ Analyze fintech startup cybersecurity risks and SOC2 compliance.
                  </div>
                </button>
                <button
                  onClick={() => handleLaunch('Audit EV battery supply chain technical benchmarks and vendor standards')}
                  className="suggestion-card"
                >
                  <div className="suggestion-card-text">
                    ⚡ Audit EV battery supply chain technical benchmarks.
                  </div>
                </button>
                <button
                  onClick={() => handleLaunch('Decompose healthcare data leak vulnerabilities and HIPAA mitigations')}
                  className="suggestion-card"
                >
                  <div className="suggestion-card-text">
                    🧬 Decompose healthcare data leaks and HIPAA constraints.
                  </div>
                </button>
              </div>
            </div>
          ) : (
            <div className="chat-feed">
              <div className="chat-bubble-user">{prompt}</div>
              <div className="chat-bubble-ai">
                <div className="ai-avatar">
                  <Sparkles className="icon icon-large" />
                </div>
                <div className="ai-response-block">
                  {isRunning && !reportMarkdown && (
                    <div className="workflow-panel">
                      <div className="workflow-heading">
                        <span className="workflow-chip">{currentStep}</span>
                        <span className="workflow-copy">Live workforce telemetry</span>
                      </div>
                      <div className="activity-note">
                        <Activity className="icon small" />
                        <span>
                          Workforce executing... Current node: <strong>{currentStep}</strong>
                        </span>
                      </div>
                      <div className="workflow-subtitle">
                        {currentStep === 'PLANNING' && 'Planner agent decomposing objectives and building task graphs...'}
                        {currentStep === 'RESEARCHING' && 'Researchers are gathering high-value technical findings.'}
                        {currentStep === 'VALIDATING' && 'Validator agent confirming integrity and compliance.'}
                        {currentStep === 'CRITIQUING' && 'Critic agent reviewing structure and quality.'}
                        {currentStep === 'REPORTING' && 'Reporter agent compiling the final executive summary.'}
                      </div>
                    </div>
                  )}

                  {reportMarkdown && (
                    <div className="report-card">
                      <div className="report-toolbar">
                        <span className="report-label">Published Document</span>
                        <button onClick={downloadReport} className="download-button">
                          <Download className="icon small" />
                          Download Report
                        </button>
                      </div>
                      <div className="report-content">{renderMarkdown(reportMarkdown)}</div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="input-container">
          <div className="input-box">
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleLaunch();
                }
              }}
              disabled={isRunning}
              placeholder="Enter a prompt here..."
              className="gemini-textarea"
            />

            <div className="input-actions">
              <button className="icon-button" title="Add files">
                <Paperclip className="icon" />
              </button>
              <button className="icon-button" title="Use microphone">
                <Mic className="icon" />
              </button>
              <button onClick={() => handleLaunch()} disabled={isRunning || !prompt} className="send-button" title="Submit goal">
                <Send className="icon" />
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="telemetry-panel">
        <div className="panel-header">
          <div className="panel-title">
            <Users className="icon" />
            <span>Spawned Workforce Registry</span>
          </div>
          <span className="panel-subtitle">Active Agents</span>
        </div>

        <div className="workflow-summary">
          <div className="workflow-headline">
            <span>Operational workflow</span>
            <span className="summary-pill">{activeAgentCount}/6 active</span>
          </div>
          <div className="workflow-line">
            {workflowSteps.map((step) => (
              <div
                key={step.id}
                className={`workflow-pill ${currentStep === step.id ? 'active' : ''}`}
              >
                {step.label}
              </div>
            ))}
          </div>
          <div className="workflow-legend">
            <span className="summary-copy">Executing: {activeAgentLabel}</span>
            <span className="summary-copy">Mode: {isBackendConnected ? 'Live backend' : 'Simulation'}</span>
          </div>
        </div>

        <div className="agent-grid">
          <div className={`agent-card ${activeAgents.planner ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">OrchestrationPlanner</span>
              <span className="agent-badge Planner">PLANNER</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.planner ? 'active' : ''}`} />
              <span>{activeAgents.planner ? activeAgents.planner.status : 'IDLE'}</span>
            </div>
          </div>

          <div className={`agent-card ${activeAgents.researcher1 ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">DeepResearchWorker #1</span>
              <span className="agent-badge Researcher">RESEARCHER</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.researcher1 ? 'active' : ''}`} />
              <span>{activeAgents.researcher1 ? activeAgents.researcher1.status : 'IDLE'}</span>
            </div>
          </div>

          <div className={`agent-card ${activeAgents.researcher2 ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">DeepResearchWorker #2</span>
              <span className="agent-badge Researcher">RESEARCHER</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.researcher2 ? 'active' : ''}`} />
              <span>{activeAgents.researcher2 ? activeAgents.researcher2.status : 'IDLE'}</span>
            </div>
          </div>

          <div className={`agent-card ${activeAgents.validator ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">QualityValidator</span>
              <span className="agent-badge Validator">VALIDATOR</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.validator ? 'active' : ''}`} />
              <span>{activeAgents.validator ? activeAgents.validator.status : 'IDLE'}</span>
            </div>
          </div>

          <div className={`agent-card ${activeAgents.critic ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">PlatformCritic</span>
              <span className="agent-badge Critic">CRITIC</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.critic ? 'active' : ''}`} />
              <span>{activeAgents.critic ? activeAgents.critic.status : 'IDLE'}</span>
            </div>
          </div>

          <div className={`agent-card ${activeAgents.reporter ? 'active' : ''}`}>
            <div className="agent-heading">
              <span className="agent-title">PlatformReporter</span>
              <span className="agent-badge Reporter">REPORTER</span>
            </div>
            <div className="agent-status">
              <span className={`status-dot ${activeAgents.reporter ? 'active' : ''}`} />
              <span>{activeAgents.reporter ? activeAgents.reporter.status : 'IDLE'}</span>
            </div>
          </div>
        </div>

        <div className="panel-header terminal-header">
          <div className="panel-title">
            <Terminal className="icon" />
            <span>Agentic Telemetry & Traces</span>
          </div>
          <span className="terminal-status" />
        </div>

        <div className="terminal-body">
          {logs.length === 0 ? (
            <div className="log-entry empty">Waiting for backend pipeline trigger...</div>
          ) : (
            logs.map((log, i) => {
              let logClass = 'system';
              if (log.type === 'RESEARCHER') logClass = 'researcher';
              if (log.type === 'VALIDATOR') logClass = 'validator';
              if (log.type === 'CRITIC') logClass = 'critic';
              if (log.type === 'ERROR') logClass = 'error';

              return (
                <div key={i} className="log-entry">
                  <span className="log-time">[{log.timestamp}]</span>
                  <span className={`log-type ${logClass}`}>{log.type}</span>
                  <span className="log-message">{log.message}</span>
                </div>
              );
            })
          )}
          <div ref={terminalEndRef} />
        </div>
      </div>
    </div>
  );
}
