/**
 * LEXIA Scene Manager
 * Manages the Three.js scene, camera, renderer, and all 3D entities.
 */

import * as THREE from 'three';
// FIXED: Use explicit path or addons if examples fails
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { LiquidBackground } from './LiquidBackground';
import { ScalesOfJustice } from './ScalesOfJustice';
import { LegalDocuments } from './LegalDocuments';
import { Gavel } from './Gavel';
import { RobotCore } from './RobotCore';
import { ParticleSystem } from './ParticleSystem';
import { LightningStream } from './LightningStream';
import { SoundManager } from '../audio/SoundManager';

export class LexiaScene {
    private scene: THREE.Scene;
    private camera: THREE.PerspectiveCamera;
    private renderer: THREE.WebGLRenderer;
    private controls: OrbitControls | null = null;

    private isPlaying: boolean = false;
    private lastTime: number = 0;
    private animationFrameId: number | null = null;

    private liquidBackground: LiquidBackground;
    private particleSystem: ParticleSystem;
    private lightningStream: LightningStream;

    // The Multi-Agent Team
    private agentReader: RobotCore;
    private agentAnalyzer: RobotCore;
    private agentWriter: RobotCore;

    private soundManager: SoundManager;

    // Legal Assets
    private scalesOfJustice: ScalesOfJustice;
    private legalDocuments: LegalDocuments;
    private gavel: Gavel;

    constructor(canvas: HTMLCanvasElement) {
        this.scene = new THREE.Scene();
        this.scene.fog = new THREE.FogExp2(0x0a0a0a, 0.02);

        this.camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 100);
        this.camera.position.set(0, 5, 15);

        this.renderer = new THREE.WebGLRenderer({
            canvas: canvas,
            antialias: true,
            alpha: true,
            powerPreference: 'high-performance',
        });
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.outputColorSpace = THREE.SRGBColorSpace;
        this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
        this.renderer.toneMappingExposure = 1.2;
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

        // Init Managers
        this.soundManager = new SoundManager();

        // 1. Background
        this.liquidBackground = new LiquidBackground();
        this.scene.add(this.liquidBackground);

        // 2. Lighting
        this.setupCinematicLighting();

        // 3. Legal Objects
        this.scalesOfJustice = new ScalesOfJustice();
        this.scene.add(this.scalesOfJustice.group);

        this.legalDocuments = new LegalDocuments();
        this.scene.add(this.legalDocuments.group);

        this.gavel = new Gavel();
        this.scene.add(this.gavel.group);

        // 4. Multi-Agent Team
        // Reader (Blue) - Left
        this.agentReader = new RobotCore(0x00D9FF);
        this.agentReader.group.position.set(-6, 4, -2);
        this.agentReader.group.rotation.y = Math.PI / 4;
        this.scene.add(this.agentReader.group);

        // Analyzer (Red) - Center Left (Back)
        this.agentAnalyzer = new RobotCore(0xFF3333);
        this.agentAnalyzer.group.position.set(-2, 5, -5);
        this.agentAnalyzer.group.rotation.y = Math.PI / 6;
        this.scene.add(this.agentAnalyzer.group);

        // Writer (Green/Gold) - Right
        this.agentWriter = new RobotCore(0xFFA500); // Gold for "Report"
        this.agentWriter.group.position.set(6, 4, -2);
        this.agentWriter.group.rotation.y = -Math.PI / 4;
        this.scene.add(this.agentWriter.group);

        // Effects
        this.particleSystem = new ParticleSystem();
        this.scene.add(this.particleSystem.instancedMesh); // FIXED: .instancedMesh or .getMesh()

        this.lightningStream = new LightningStream();
        this.scene.add(this.lightningStream.group); // FIXED: .group

        // Event Listeners
        window.addEventListener('resize', this.onWindowResize.bind(this));
    }

    private setupCinematicLighting(): void {
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.2);
        this.scene.add(ambientLight);

        const pointLight1 = new THREE.PointLight(0xffaa00, 2, 50);
        pointLight1.position.set(5, 10, 5);
        pointLight1.castShadow = true;
        this.scene.add(pointLight1);

        const pointLight2 = new THREE.PointLight(0x00aaff, 1, 50);
        pointLight2.position.set(-5, 10, 5);
        this.scene.add(pointLight2);

        // Volumetric-ish Spot
        const spotLight = new THREE.SpotLight(0xffffff, 5, 20, Math.PI / 6, 0.5, 1);
        spotLight.position.set(0, 10, 0);
        spotLight.target.position.set(0, 0, 0);
        spotLight.castShadow = true;
        this.scene.add(spotLight);
        this.scene.add(spotLight.target);
    }

    public start(): void {
        this.isPlaying = true;
        this.lastTime = Date.now();
        this.animate();
        this.soundManager.resume();
        this.soundManager.startRobotHum();
    }

    public stop(): void {
        this.isPlaying = false;
        if (this.animationFrameId) {
            cancelAnimationFrame(this.animationFrameId);
        }
    }

    public dispose(): void {
        this.stop();
        window.removeEventListener('resize', this.onWindowResize.bind(this));

        // Dispose of Three.js objects
        this.scene.traverse((object) => {
            if (object instanceof THREE.Mesh) {
                object.geometry.dispose();
                if (Array.isArray(object.material)) {
                    object.material.forEach(material => material.dispose());
                } else {
                    object.material.dispose();
                }
            }
        });

        this.renderer.dispose();
    }

    private onWindowResize(): void {
        if (!this.camera || !this.renderer) return;

        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }

    private animate(): void {
        if (!this.isPlaying) return;

        this.animationFrameId = requestAnimationFrame(this.animate.bind(this));

        const now = Date.now();
        const deltaTime = (now - this.lastTime) * 0.001;
        this.lastTime = now;

        this.update(deltaTime);
        this.renderer.render(this.scene, this.camera);
    }

    private update(deltaTime: number): void {
        this.controls?.update();

        // Update Agent Team
        this.agentReader.update(deltaTime);
        this.agentAnalyzer.update(deltaTime);
        this.agentWriter.update(deltaTime);

        // Simple Float for Agents
        const time = Date.now() * 0.001;
        this.agentReader.group.position.y += Math.sin(time) * 0.002;
        this.agentAnalyzer.group.position.y += Math.sin(time + 1) * 0.002;
        this.agentWriter.group.position.y += Math.sin(time + 2) * 0.002;

        this.scalesOfJustice.update(deltaTime);
        this.liquidBackground.update(deltaTime);
        this.particleSystem.update(deltaTime);

        // FIXED: Removed lightningStream.update(deltaTime)
        // FIXED: Removed gavel.update(deltaTime)
    }

    public getAnimationTargets() {
        return {
            scene: this.scene,
            camera: this.camera,
            agentReader: this.agentReader,
            agentAnalyzer: this.agentAnalyzer,
            agentWriter: this.agentWriter,
            legalDocuments: this.legalDocuments,
            scalesOfJustice: this.scalesOfJustice,
            gavel: this.gavel,
            particleSystem: this.particleSystem,
            lightningStream: this.lightningStream,
            soundManager: this.soundManager
        };
    }
}
