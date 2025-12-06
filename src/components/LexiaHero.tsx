/**
 * LEXIA Hero Component
 * Main component orchestrating the legal storytelling experience
 */

import React, { useEffect, useRef, useState } from 'react';
import { LexiaScene } from '../three/LexiaScene';
import { MasterTimeline } from '../animation/MasterTimeline';
import { FloatingConsole } from './FloatingConsole';
import { ResultsPanel } from './ResultsPanel';
import { Controls } from './Controls';
import { Microcopy } from './Microcopy';
import './LexiaHero.css';

export const LexiaHero: React.FC = () => {
    const canvasRef = useRef<HTMLCanvasElement>(null);
    const sceneRef = useRef<LexiaScene | null>(null);
    const timelineRef = useRef<MasterTimeline | null>(null);

    const [isPlaying, setIsPlaying] = useState(false);
    const [currentPhase, setCurrentPhase] = useState<string>('idle');
    const [showResults, setShowResults] = useState(false);
    const [resultsData, setResultsData] = useState<any>(null);
    const [inputText, setInputText] = useState('');

    useEffect(() => {
        if (!canvasRef.current) return;

        // Initialize scene
        const scene = new LexiaScene(canvasRef.current);
        sceneRef.current = scene;
        scene.start();

        // Initialize timeline
        const timeline = new MasterTimeline(scene);
        timelineRef.current = timeline;

        // Setup timeline callbacks
        const gsapTimeline = timeline.getTimeline();

        gsapTimeline.eventCallback('onUpdate', () => {
            const time = gsapTimeline.time();

            if (time < 3) setCurrentPhase('arrival');
            else if (time < 6) setCurrentPhase('gathering');
            else if (time < 9) setCurrentPhase('judgment');
            else setCurrentPhase('revelation');
        });

        gsapTimeline.eventCallback('onComplete', () => {
            setShowResults(true);
            setIsPlaying(false);
        });

        // Cleanup
        return () => {
            scene.dispose();
        };
    }, []);

    const handleRun = async (text: string, file?: File) => {
        if (!timelineRef.current) return;

        setInputText(text);
        setIsPlaying(true);
        setShowResults(false);

        // Start the cinematic sequence
        timelineRef.current.reset();
        timelineRef.current.play();

        // Simulate backend call
        setTimeout(async () => {
            const mockResults = {
                regulation_id: 'GDPR-2024',
                date_processed: new Date().toISOString(),
                total_risks_flagged: 3,
                risks: [
                    {
                        policy_id: 'POL-001',
                        severity: 'HIGH',
                        divergence_summary: 'Data retention period exceeds GDPR limits',
                        conflicting_policy_excerpt: 'User data retained for 5 years',
                        new_rule_excerpt: 'Article 5(1)(e): Data must not be kept longer than necessary',
                        recommendation: 'Reduce retention period to 2 years maximum',
                    },
                    {
                        policy_id: 'POL-002',
                        severity: 'MEDIUM',
                        divergence_summary: 'Missing explicit consent mechanism',
                        conflicting_policy_excerpt: 'Implied consent through continued use',
                        new_rule_excerpt: 'Article 7: Consent must be explicit and freely given',
                        recommendation: 'Implement explicit consent checkbox',
                    },
                    {
                        policy_id: 'POL-003',
                        severity: 'LOW',
                        divergence_summary: 'Privacy policy language complexity',
                        conflicting_policy_excerpt: 'Technical legal terminology',
                        new_rule_excerpt: 'Recital 58: Information should be easily accessible and easy to understand',
                        recommendation: 'Simplify privacy policy language',
                    },
                ],
            };

            setResultsData(mockResults);
        }, 12000); // 12-second timeline
    };

    const handleSkip = () => {
        if (!timelineRef.current) return;
        timelineRef.current.skipToResults();
        setShowResults(true);
        setIsPlaying(false);
    };

    return (
        <div className="lexia-hero">
            <canvas ref={canvasRef} className="lexia-canvas" />

            <div className="lexia-ui-overlay">
                {!isPlaying && !showResults && (
                    <FloatingConsole onRun={handleRun} />
                )}

                {isPlaying && (
                    <>
                        <Microcopy phase={currentPhase} />
                        <Controls onSkip={handleSkip} />
                    </>
                )}

                {showResults && resultsData && (
                    <ResultsPanel
                        data={resultsData}
                        onNewAnalysis={() => {
                            setShowResults(false);
                            setIsPlaying(false);
                            if (timelineRef.current) {
                                timelineRef.current.reset();
                            }
                        }}
                    />
                )}
            </div>
        </div>
    );
};
