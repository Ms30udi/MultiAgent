/**
 * PHOTOREALISTIC SCALES OF JUSTICE - STABLE PIVOT SYSTEM
 */

import * as THREE from 'three';

export class ScalesOfJustice {
    public group: THREE.Group;
    private leftScale!: THREE.Mesh;
    private rightScale!: THREE.Mesh;
    private beam!: THREE.Mesh;
    private pillar!: THREE.Mesh;
    private base!: THREE.Mesh;

    // Stable Pivot Hierarchy
    private pivotGroup!: THREE.Group;
    private leftHanger!: THREE.Group;
    private rightHanger!: THREE.Group;

    // Physics state
    private angle: number = 0;
    private angularVelocity: number = 0;
    private targetAngle: number = 0;
    private damping: number = 0.98;
    private stiffness: number = 2.0;
    private lastCombinedWeight: number = 0;

    constructor() {
        this.group = new THREE.Group();
        this.group.name = 'ScalesOfJustice';

        this.createBase();
        this.createPillar();
        this.createPivotSystem();
    }

    public getLeftPlate(): THREE.Object3D { return this.leftScale; }
    public getRightPlate(): THREE.Object3D { return this.rightScale; }

    private createBase(): void {
        const geometry = new THREE.CylinderGeometry(0.8, 0.9, 0.3, 32);
        const material = new THREE.MeshStandardMaterial({
            color: 0xE6DFD7, metalness: 0.1, roughness: 0.3
        });
        this.base = new THREE.Mesh(geometry, material);
        this.base.position.y = -1.65;
        this.base.receiveShadow = true;
        this.group.add(this.base);
    }

    private createPillar(): void {
        const geometry = new THREE.CylinderGeometry(0.15, 0.18, 3, 16);
        const material = new THREE.MeshStandardMaterial({
            color: 0xB8860B, metalness: 0.95, roughness: 0.25
        });
        this.pillar = new THREE.Mesh(geometry, material);
        this.pillar.castShadow = true;
        this.group.add(this.pillar);

        // Capital
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.18, 0.2, 16), material);
        cap.position.y = 1.6;
        this.pillar.add(cap);
    }

    private createPivotSystem(): void {
        // PIVOT GROUP: The main oscillating element
        // Centered at the top of the pillar (0, 1.5, 0)
        this.pivotGroup = new THREE.Group();
        this.pivotGroup.position.set(0, 1.5, 0);
        this.group.add(this.pivotGroup);

        // 1. VISUAL BEAM (Child of Pivot)
        const shape = new THREE.Shape();
        const radius = 0.08;
        for (let i = 0; i < 8; i++) {
            const a = (i / 8) * Math.PI * 2;
            const x = Math.cos(a) * radius, y = Math.sin(a) * radius;
            i === 0 ? shape.moveTo(x, y) : shape.lineTo(x, y);
        }
        shape.closePath();

        const beamGeo = new THREE.ExtrudeGeometry(shape, { depth: 4, steps: 1, bevelEnabled: false });
        beamGeo.translate(0, 0, -2); // Center Z: -2 to +2

        const brassMat = new THREE.MeshStandardMaterial({
            color: 0xB8860B, metalness: 0.95, roughness: 0.2
        });

        this.beam = new THREE.Mesh(beamGeo, brassMat);
        this.beam.rotation.y = Math.PI / 2; // Align along X axis
        this.pivotGroup.add(this.beam);

        // 2. HANGERS (Children of Pivot)
        // Left (-2, 0, 0)
        this.leftHanger = new THREE.Group();
        this.leftHanger.position.set(-2, 0, 0);
        this.pivotGroup.add(this.leftHanger);

        // Right (2, 0, 0)
        this.rightHanger = new THREE.Group();
        this.rightHanger.position.set(2, 0, 0);
        this.pivotGroup.add(this.rightHanger);

        // 3. SUSPENSION (Chains + Plates)
        this.buildSuspension(this.leftHanger, true);
        this.buildSuspension(this.rightHanger, false);
    }

    private buildSuspension(hanger: THREE.Group, isLeft: boolean): void {
        const linkGeo = new THREE.TorusGeometry(0.03, 0.01, 8, 16);
        const chainMat = new THREE.MeshStandardMaterial({ color: 0x8B7355, metalness: 0.9, roughness: 0.3 });

        // Chains
        for (let i = 0; i < 15; i++) {
            const link = new THREE.Mesh(linkGeo, chainMat);
            link.position.y = -i * 0.1;
            link.rotation.y = i % 2 === 0 ? 0 : Math.PI / 2;
            hanger.add(link);
        }

        // Plate
        const plateGeo = new THREE.CylinderGeometry(0.5, 0.5, 0.03, 32);
        const plateMat = new THREE.MeshStandardMaterial({
            color: 0xDAA520, metalness: 0.95, roughness: 0.15, envMapIntensity: 2.0
        });

        const plate = new THREE.Mesh(plateGeo, plateMat);
        plate.position.y = -1.5;
        plate.castShadow = true;
        hanger.add(plate);

        if (isLeft) this.leftScale = plate;
        else this.rightScale = plate;
    }

    public tiltScales(leftWeight: number, rightWeight: number): void {
        const maxTilt = 0.35;
        this.targetAngle = Math.max(-maxTilt, Math.min(maxTilt, (leftWeight - rightWeight) * 0.15));

        if (Math.abs((leftWeight + rightWeight) - this.lastCombinedWeight) > 0.5) {
            this.angularVelocity += (Math.random() - 0.5) * 0.05;
        }
        this.lastCombinedWeight = leftWeight + rightWeight;
    }

    public balanceScales(): void { this.targetAngle = 0; }

    public setGlow(intensity: number): void {
        if (!this.leftScale || !this.rightScale) return;
        (this.leftScale.material as THREE.MeshStandardMaterial).emissiveIntensity = intensity * 0.3;
        (this.rightScale.material as THREE.MeshStandardMaterial).emissiveIntensity = intensity * 0.3;
    }

    public update(deltaTime: number): void {
        if (isNaN(deltaTime) || deltaTime > 0.1) deltaTime = 0.016; // Safety

        // Physics Integration
        const force = -this.stiffness * (this.angle - this.targetAngle);
        this.angularVelocity += force * deltaTime;
        this.angularVelocity *= this.damping;
        this.angle += this.angularVelocity * deltaTime;

        // Nan Check
        if (isNaN(this.angle)) { this.angle = 0; this.angularVelocity = 0; }

        // Apply to Hierarchy (Using Euler - STABLE)
        if (this.pivotGroup) {
            this.pivotGroup.rotation.z = this.angle;
        }

        // Counter-Rotate Hangers + Swing
        // They need to rotate opposite to the pivot (-angle) to stay vertical
        // Plus swing physics
        const swing = -this.angularVelocity * 0.2;
        const totalRot = -this.angle + swing;

        if (this.leftHanger) this.leftHanger.rotation.z = totalRot;
        if (this.rightHanger) this.rightHanger.rotation.z = totalRot;
    }
}
