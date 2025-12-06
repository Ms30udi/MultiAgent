/**
 * Floating Console Component
 * Glass slab with input area and RUN button
 */

import React, { useState, useRef } from 'react';
import './FloatingConsole.css';

interface FloatingConsoleProps {
    onRun: (text: string, file?: File) => void;
}

export const FloatingConsole: React.FC<FloatingConsoleProps> = ({ onRun }) => {
    const [inputValue, setInputValue] = useState('');
    const [selectedFile, setSelectedFile] = useState<File | null>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleRun = () => {
        if (!inputValue.trim() && !selectedFile) return;
        onRun(inputValue, selectedFile || undefined);
    };

    const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file && file.type === 'application/pdf') {
            setSelectedFile(file);
        }
    };

    const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
        // Allow default paste behavior
    };

    return (
        <div className="floating-console">
            <div className="console-glass">
                <div className="console-inner">
                    <div className="console-header">
                        <h1 className="console-title">LEXIA</h1>
                        <p className="console-subtitle serif">
                            Regulatory Compliance Analysis
                        </p>
                    </div>

                    <div className="console-input-area">
                        <textarea
                            className="console-textarea"
                            placeholder="Describe your policy or paste text here..."
                            value={inputValue}
                            onChange={(e) => setInputValue(e.target.value)}
                            onPaste={handlePaste}
                            rows={1}
                        />
                    </div>

                    <div className="console-actions">
                        <label className="file-upload-trigger">
                            <input
                                ref={fileInputRef}
                                type="file"
                                accept=".pdf"
                                onChange={handleFileSelect}
                                style={{ display: 'none' }}
                            />
                            <span className="file-icon">📎</span>
                            <span className="file-text">{selectedFile ? selectedFile.name : 'Attach PDF Policy'}</span>
                            {selectedFile && (
                                <button className="file-remove" onClick={(e) => {
                                    e.preventDefault();
                                    setSelectedFile(null);
                                }}>✕</button>
                            )}
                        </label>

                        <button
                            className="btn-run"
                            onClick={handleRun}
                            disabled={!inputValue.trim() && !selectedFile}
                        >
                            Run Analysis
                        </button>
                    </div>

                    <div className="helper-chip">
                        <span>AI AGENT • SECURE ENVIRONMENT</span>
                    </div>
                </div>
            </div>
        </div>
    );
};
