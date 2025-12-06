/**
 * LEXIA Robot Core
 * Humanoid Agent with Scanner Capabilities
 */

import * as THREE from 'three';

export class RobotCore {
    public group: THREE.Group;

    // Legacy properties for compatibility (unused but kept for safety)
    private rings: THREE.Mesh[] = [];
    private lens: THREE.Mesh | null = null;
    private innerGlow: THREE.PointLight | null = null;

    // New Humanoid properties
    private scannerBeam: THREE.Mesh;
    private scannerLight: THREE.SpotLight;

    constructor(roleColor: number = 0x00D9FF) {
        this.group = new THREE.Group();
        this.group.name = 'RobotAgent';

        // Initialize scanner props
        this.scannerBeam = new THREE.Mesh();
        this.scannerLight = new THREE.SpotLight();

        this.createHumanoid(roleColor);
    }

    private createHumanoid(roleColor: number): void {
        const metalMaterial = new THREE.MeshStandardMaterial({
            color: 0xE0E0E0,
            metalness: 0.9,
            roughness: 0.2,
            envMapIntensity: 1.5
        });

        const darkJointMaterial = new THREE.MeshStandardMaterial({
            color: 0x222222,
            metalness: 0.5,
            roughness: 0.5
        });

        const glowMaterial = new THREE.MeshBasicMaterial({
            color: roleColor
        });

        // 1. HEAD
        const headGeo = new THREE.BoxGeometry(0.4, 0.5, 0.45);
        const head = new THREE.Mesh(headGeo, metalMaterial);
        head.position.y = 1.6;
        this.group.add(head);

        // Eyes (Visor)
        const visorGeo = new THREE.BoxGeometry(0.35, 0.1, 0.05);
        const visor = new THREE.Mesh(visorGeo, glowMaterial);
        visor.position.set(0, 0.05, 0.23); // Front of face
        head.add(visor);
        this.lens = visor; // Link for legacy visual

        // Antenna
        const antStem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.3), darkJointMaterial);
        antStem.position.set(0.15, 0.4, 0);
        head.add(antStem);

        // 5. SCANNER BEAM (Invisible by default)
        // Cone pointing forward from eyes
        const beamGeo = new THREE.ConeGeometry(0.5, 4, 32, 1, true);
        beamGeo.translate(0, -2, 0); // Pivot at top (origin)
        beamGeo.rotateX(-Math.PI / 2); // Point forward along Z

        const beamMat = new THREE.MeshBasicMaterial({
            color: roleColor,
            transparent: true,
            opacity: 0.0,
            side: THREE.DoubleSide,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
        });

        this.scannerBeam = new THREE.Mesh(beamGeo, beamMat);
        this.scannerBeam.position.set(0, 0.05, 0.25); // At Visor z + offset
        head.add(this.scannerBeam);

        // Actual Light
        this.scannerLight = new THREE.SpotLight(roleColor, 0, 10, Math.PI / 6, 0.5, 1);
        this.scannerLight.position.set(0, 0.05, 0.25);
        this.scannerLight.target.position.set(0, 0, 5); // Default forward
        head.add(this.scannerLight);
        head.add(this.scannerLight.target);

        // 2. BODY (Torso)
        const torsoGeo = new THREE.CylinderGeometry(0.3, 0.4, 0.8, 8);
        const torso = new THREE.Mesh(torsoGeo, metalMaterial);
        torso.position.y = 0.9;
        this.group.add(torso);

        // Chest Light
        const chestLightGeo = new THREE.CircleGeometry(0.1, 16);
        const chestLight = new THREE.Mesh(chestLightGeo, glowMaterial);
        chestLight.position.set(0, 0.1, 0.35);
        torso.add(chestLight);

        // Neck
        const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.2), darkJointMaterial);
        neck.position.y = 1.35;
        this.group.add(neck);

        // 3. ARMS
        const shoulderGeo = new THREE.SphereGeometry(0.15);

        const leftShoulder = new THREE.Mesh(shoulderGeo, metalMaterial);
        leftShoulder.position.set(-0.5, 1.2, 0);
        this.group.add(leftShoulder);
        const leftArm = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.6), metalMaterial);
        leftArm.position.y = -0.3;
        leftShoulder.add(leftArm);

        const rightShoulder = new THREE.Mesh(shoulderGeo, metalMaterial);
        rightShoulder.position.set(0.5, 1.2, 0);
        this.group.add(rightShoulder);
        const rightArm = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.6), metalMaterial);
        rightArm.position.y = -0.3;
        rightShoulder.add(rightArm);

        // 4. LOWER BODY
        const skirtGeo = new THREE.CylinderGeometry(0.38, 0.1, 0.4, 8);
        const skirt = new THREE.Mesh(skirtGeo, darkJointMaterial);
        skirt.position.y = 0.3;
        this.group.add(skirt);

        // Thruster glow
        const thrusterGeo = new THREE.RingGeometry(0.05, 0.15, 16);
        const thruster = new THREE.Mesh(thrusterGeo, glowMaterial);
        thruster.rotation.x = Math.PI / 2;
        thruster.position.y = 0.1;
        this.group.add(thruster);

        this.innerGlow = new THREE.PointLight(roleColor, 1, 2);
        this.group.add(this.innerGlow);
    }

    /**
     * Update loop for continuous animations
     */
    public update(deltaTime: number): void {
        // Humanoid idle animation handled by GSAP or simplistic motion in Scene
    }

    /**
     * Control the scanner beam intensity (0.0 to 1.0)
     */
    public setScannerIntensity(intensity: number): void {
        if (this.scannerBeam) {
            (this.scannerBeam.material as THREE.MeshBasicMaterial).opacity = intensity * 0.2; // Max opacity 0.2 for subtle beam
        }
        if (this.scannerLight) {
            this.scannerLight.intensity = intensity * 3.0;
        }
    }

    // Getters for animation compatibility
    public getRings(): THREE.Mesh[] { return this.rings; }
    public getLens(): THREE.Mesh | null { return this.lens; }
    public getInnerGlow(): THREE.PointLight | null { return this.innerGlow; }
}
