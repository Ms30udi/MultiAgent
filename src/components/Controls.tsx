/**
 * Controls Component
 * Skip button and settings during sequence playback
 */

import React from 'react';
import './Controls.css';

interface ControlsProps {
    onSkip: () => void;
}

export const Controls: React.FC<ControlsProps> = ({ onSkip }) => {
    return (
        <div className="controls">
            <button className="btn-skip" onClick={onSkip}>
                <span className="skip-icon">⏭</span>
                <span className="skip-text">Skip to Results</span>
            </button>
        </div>
    );
};
