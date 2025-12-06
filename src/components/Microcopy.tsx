/**
 * Microcopy Component
 * Phase-specific status messages
 */

import React from 'react';
import './Microcopy.css';

interface MicrocopyProps {
    phase: string;
}

const PHASE_MESSAGES: Record<string, string> = {
    idle: 'Ready for Analysis',
    arrival: 'New regulation received',
    gathering: 'Gathering policy documents',
    judgment: 'Rendering judgment',
    revelation: 'Revealing violations',
};

export const Microcopy: React.FC<MicrocopyProps> = ({ phase }) => {
    const message = PHASE_MESSAGES[phase] || 'Processing...';

    return (
        <div className="microcopy">
            <div className="microcopy-content">
                <div className="microcopy-spinner"></div>
                <span className="microcopy-text">{message}</span>
            </div>
        </div>
    );
};
