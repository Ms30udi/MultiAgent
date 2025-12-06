/**
 * Results Panel Component
 * Displays structured compliance analysis results
 */

import React, { useState } from 'react';
import './ResultsPanel.css';

interface Risk {
    policy_id: string;
    severity: 'HIGH' | 'MEDIUM' | 'LOW';
    divergence_summary: string;
    conflicting_policy_excerpt: string;
    new_rule_excerpt: string;
    recommendation: string;
}

interface ResultsData {
    regulation_id: string;
    date_processed: string;
    total_risks_flagged: number;
    risks: Risk[];
}

interface ResultsPanelProps {
    data: ResultsData;
    onNewAnalysis: () => void;
}

export const ResultsPanel: React.FC<ResultsPanelProps> = ({ data, onNewAnalysis }) => {
    const [showJSON, setShowJSON] = useState(false);
    const [expandedRisk, setExpandedRisk] = useState<number | null>(0);

    const getSeverityClass = (severity: string) => {
        return `badge badge-${severity.toLowerCase()}`;
    };

    const copyJSON = () => {
        navigator.clipboard.writeText(JSON.stringify(data, null, 2));
    };

    const exportJSON = () => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `lexia-analysis-${data.regulation_id}.json`;
        a.click();
        URL.revokeObjectURL(url);
    };

    return (
        <div className="results-panel">
            <div className="results-glass">
                <div className="results-header">
                    <h2 className="results-title">Analysis Complete</h2>
                    <div className="results-meta">
                        <div className="meta-item">
                            <span className="meta-label">Regulation</span>
                            <span className="meta-value">{data.regulation_id}</span>
                        </div>
                        <div className="meta-item">
                            <span className="meta-label">Risks</span>
                            <span className="meta-value">{data.total_risks_flagged}</span>
                        </div>
                    </div>
                </div>

                <div className="results-scroll-area">
                    <div className="results-summary">
                        <p className="summary-text">
                            {data.total_risks_flagged === 0
                                ? 'No compliance risks detected. Your policies align with the regulation.'
                                : `Found ${data.total_risks_flagged} compliance ${data.total_risks_flagged === 1 ? 'risk' : 'risks'} requiring attention.`
                            }
                        </p>
                    </div>

                    {data.risks.length > 0 && (
                        <div className="results-risks">
                            {data.risks.map((risk, index) => (
                                <div
                                    key={index}
                                    className={`risk-card ${expandedRisk === index ? 'expanded' : ''}`}
                                    onClick={() => setExpandedRisk(expandedRisk === index ? null : index)}
                                >
                                    <div className="risk-header">
                                        <span className={`risk-badge badge-${risk.severity.toLowerCase()}`}>
                                            {risk.severity}
                                        </span>
                                        <span className="risk-id mono">{risk.policy_id}</span>
                                    </div>

                                    <div className="risk-summary-text">
                                        {risk.divergence_summary}
                                    </div>

                                    {expandedRisk === index && (
                                        <div className="risk-details">
                                            <div className="detail-section">
                                                <div className="detail-label">Your Policy</div>
                                                <div className="detail-content">{risk.conflicting_policy_excerpt}</div>
                                            </div>

                                            <div className="detail-section">
                                                <div className="detail-label">Regulation</div>
                                                <div className="detail-content">{risk.new_rule_excerpt}</div>
                                            </div>

                                            <div className="recommendation-box">
                                                <div className="detail-label" style={{ color: '#a5f3fc' }}>Recommendation</div>
                                                <div className="rec-text">{risk.recommendation}</div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                <div className="results-footer">
                    <button className="btn-action" onClick={copyJSON}>Copy JSON</button>
                    <button className="btn-action" onClick={exportJSON}>Export Report</button>
                    <button className="btn-action btn-primary-action" onClick={onNewAnalysis}>New Analysis</button>
                </div>
            </div>
        </div>
    );
};
