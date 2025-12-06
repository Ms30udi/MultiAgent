/**
 * LEXIA Master Timeline
 * Cinematic legal storytelling with Sound and Animation
 * Orchestrates the Multi-Agent Team (Reader, Analyzer, Writer)
 */

import gsap from 'gsap';
import * as THREE from 'three';
import { LexiaScene } from '../three/LexiaScene';

export class MasterTimeline {
    private timeline: gsap.core.Timeline;
    private scene: LexiaScene;

    constructor(scene: LexiaScene) {
        this.scene = scene;
        this.timeline = gsap.timeline({
            paused: true,
            onComplete: () => console.log('⚖️ LEGAL ANALYSIS COMPLETE'),
        });

        this.buildLegalStory();
    }

    private buildLegalStory(): void {
        // ACT 1: ARRIVAL (0 → 3s)
        this.timeline.add('arrival', 0);
        this.addArrival();

        // ACT 2: GATHERING (3 → 6s)
        this.timeline.add('gathering', 3);
        this.addGathering();

        // ACT 3: JUDGMENT (6 → 9s)
        this.timeline.add('judgment', 6);
        this.addJudgment();

        // ACT 4: REVELATION (9 → 12s)
        this.timeline.add('revelation', 9);
        this.addRevelation();
    }

    private addArrival(): void {
        const { legalDocuments, scalesOfJustice, camera, soundManager } = this.scene.getAnimationTargets();

        // Audio Cue
        soundManager.playSwoosh();

        // Camera push with slight rotation for cinematic feel
        this.timeline.to(camera.position, {
            z: 10,
            y: 2.5,
            duration: 3.0,
            ease: 'power2.out',
        }, 'arrival');

        this.timeline.to(camera.rotation, {
            x: -0.1,
            duration: 3.0,
            ease: 'power2.out',
        }, 'arrival');

        // Scales glow
        this.timeline.to({}, {
            duration: 3.0,
            ease: 'power2.out',
            onUpdate: function () {
                const progress = this.progress();
                scalesOfJustice.setGlow(progress * 0.6);
            },
        }, 'arrival');

        // Documents appear
        this.timeline.call(() => {
            legalDocuments.createDocumentStack(8, new THREE.Vector3(0, 2, -5), 5);
        }, [], 'arrival+=0.5');
    }

    private addGathering(): void {
        const { legalDocuments, lightningStream, scalesOfJustice, agentReader, soundManager } = this.scene.getAnimationTargets();

        // AGENT 1: READER (Blue) - Moves to inspect
        this.timeline.to(agentReader.group.position, {
            x: -2, y: 3, z: 2,
            duration: 2.0,
            ease: 'power2.out'
        }, 'gathering');

        this.timeline.to(agentReader.group.rotation, {
            y: -Math.PI / 4,
            duration: 2.0
        }, 'gathering');

        // Scan Beam Activate
        this.timeline.to({}, {
            duration: 0.5,
            onUpdate: function () {
                agentReader.setScannerIntensity(this.progress());
            }
        }, 'gathering+=2.0');

        // Scan Sweep
        this.timeline.to(agentReader.group.rotation, {
            y: -Math.PI / 2, // Sweep right
            duration: 2.0,
            yoyo: true,
            repeat: 1,
            ease: 'sine.inOut',
            onStart: () => soundManager.playSwoosh()
        }, 'gathering+=2.5');

        // Beam Deactivate
        this.timeline.to({}, {
            duration: 0.5,
            onUpdate: function () {
                agentReader.setScannerIntensity(1 - this.progress());
            }
        }, 'gathering+=6.5');

        // Documents fly
        this.timeline.call(() => {
            const docs = legalDocuments.group.children as THREE.Mesh[];

            docs.forEach((doc, index) => {
                setTimeout(() => {
                    // Even indices -> Left Plate, Odd -> Right Plate
                    const targetObj = index % 2 === 0 ?
                        scalesOfJustice.getLeftPlate() :
                        scalesOfJustice.getRightPlate();

                    const lightningTarget = new THREE.Vector3();
                    targetObj.getWorldPosition(lightningTarget);

                    legalDocuments.flyDocument(doc, targetObj, 2.0);

                    setTimeout(() => {
                        lightningStream.createDataStream(doc.position.clone(), lightningTarget, 2);
                    }, 1500);
                }, index * 250);
            });
        }, [], 'gathering');

        // Scales tilt
        this.timeline.to({}, {
            duration: 2.5,
            ease: 'power2.inOut',
            onUpdate: function () {
                const progress = this.progress();
                scalesOfJustice.tiltScales(progress * 3, 0);
            },
        }, 'gathering+=0.5');

        // Highlight violations
        this.timeline.call(() => {
            const docs = legalDocuments.group.children as THREE.Mesh[];
            docs.forEach((doc, index) => {
                if (index % 2 === 0) {
                    setTimeout(() => {
                        legalDocuments.highlightDocument(doc, 0xFF2222);
                    }, index * 200);
                }
            });
        }, [], 'gathering+=1.5');
    }

    private addJudgment(): void {
        const { gavel, scalesOfJustice, soundManager, agentAnalyzer } = this.scene.getAnimationTargets();

        // AGENT 2: ANALYZER (Red)
        this.timeline.to(agentAnalyzer.group.position, {
            x: 0, y: 4, z: -2,
            duration: 2.0,
            ease: 'power2.inOut'
        }, 'judgment');

        // Gavel strikes
        this.timeline.call(() => {
            gavel.strike();
            soundManager.playGavelStrike();
        }, [], 'judgment+=0.5');

        this.timeline.call(() => {
            gavel.strike();
            soundManager.playGavelStrike();
        }, [], 'judgment+=1.5');

        this.timeline.call(() => {
            gavel.strike();
            soundManager.playGavelStrike();
        }, [], 'judgment+=2.5');

        // Scales glow
        this.timeline.to({}, {
            duration: 2.0,
            ease: 'power2.out',
            onUpdate: function () {
                const progress = this.progress();
                scalesOfJustice.setGlow(0.6 + progress * 0.8);
            },
        }, 'judgment+=0.5');
    }

    private addRevelation(): void {
        const { scalesOfJustice, camera, soundManager, agentWriter } = this.scene.getAnimationTargets();

        // AGENT 3: WRITER (Gold)
        soundManager.playSwoosh();

        this.timeline.to(agentWriter.group.position, {
            x: 2, y: 3, z: 5,
            duration: 2.0,
            ease: 'power2.out'
        }, 'revelation');

        // Camera pulls back
        this.timeline.to(camera.position, {
            y: 5,
            z: 14,
            duration: 3.0,
            ease: 'power2.inOut',
        }, 'revelation');

        // Scales balance
        this.timeline.to({}, {
            duration: 2.0,
            ease: 'elastic.out(1, 0.5)',
            onUpdate: function () {
                const progress = this.progress();
                scalesOfJustice.tiltScales(3 * (1 - progress), 0);
            },
        }, 'revelation+=1.5');
    }

    public play(): void {
        this.timeline.play();
    }

    public pause(): void {
        this.timeline.pause();
    }

    public skipToResults(): void {
        this.timeline.seek('revelation');
    }

    public reset(): void {
        this.timeline.seek(0);
        this.timeline.pause();
    }

    public getTimeline(): gsap.core.Timeline {
        return this.timeline;
    }
}
