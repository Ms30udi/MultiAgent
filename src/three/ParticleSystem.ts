/**
 * LEXIA Particle System
 * GPU-instanced particles for vortex, ribbons, and sigil formation
 */

import * as THREE from 'three';

export class ParticleSystem {
    public instancedMesh: THREE.InstancedMesh;
    private particles: Array<{
        position: THREE.Vector3;
        velocity: THREE.Vector3;
        life: number;
    }> = [];
    private dummy = new THREE.Object3D();
    private particleCount: number;

    constructor(count: number = 5000) {
        this.particleCount = count;

        const geometry = new THREE.SphereGeometry(0.02, 8, 8);
        const material = new THREE.MeshBasicMaterial({
            color: 0x00D9FF,
            transparent: true,
            opacity: 0.8,
        });

        this.instancedMesh = new THREE.InstancedMesh(geometry, material, count);
        this.instancedMesh.name = 'ParticleSystem';

        this.initializeParticles();
    }

    private initializeParticles(): void {
        for (let i = 0; i < this.particleCount; i++) {
            this.particles.push({
                position: new THREE.Vector3(
                    (Math.random() - 0.5) * 10,
                    (Math.random() - 0.5) * 10,
                    (Math.random() - 0.5) * 10
                ),
                velocity: new THREE.Vector3(
                    (Math.random() - 0.5) * 0.02,
                    (Math.random() - 0.5) * 0.02,
                    (Math.random() - 0.5) * 0.02
                ),
                life: Math.random(),
            });

            // Set initial matrix (hidden)
            this.dummy.position.copy(this.particles[i].position);
            this.dummy.scale.set(0, 0, 0);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Create idle floating particles (Phase 0)
     */
    public createIdleParticles(count: number = 100): void {
        for (let i = 0; i < Math.min(count, this.particleCount); i++) {
            const particle = this.particles[i];
            particle.position.set(
                (Math.random() - 0.5) * 8,
                (Math.random() - 0.5) * 8,
                (Math.random() - 0.5) * 8
            );
            particle.velocity.set(
                (Math.random() - 0.5) * 0.01,
                Math.random() * 0.02,
                (Math.random() - 0.5) * 0.01
            );

            this.dummy.position.copy(particle.position);
            this.dummy.scale.set(0.3, 0.3, 0.3);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Create vortex effect (Phase 5: Computation Storm)
     */
    public createVortex(center: THREE.Vector3, radius: number, height: number): void {
        for (let i = 0; i < this.particleCount; i++) {
            const angle = (i / this.particleCount) * Math.PI * 4;
            const r = radius * (i / this.particleCount);
            const y = (i / this.particleCount) * height - height / 2;

            const particle = this.particles[i];
            particle.position.set(
                center.x + Math.cos(angle) * r,
                center.y + y,
                center.z + Math.sin(angle) * r
            );

            // Tangential velocity for rotation
            particle.velocity.set(
                -Math.sin(angle) * 0.05,
                0.02,
                Math.cos(angle) * 0.05
            );

            this.dummy.position.copy(particle.position);
            this.dummy.scale.set(1, 1, 1);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Create data ribbons (Phase 4: Policy Ingestion)
     */
    public createRibbons(startPositions: THREE.Vector3[], target: THREE.Vector3): void {
        const particlesPerRibbon = Math.floor(this.particleCount / startPositions.length);

        startPositions.forEach((start, ribbonIndex) => {
            for (let i = 0; i < particlesPerRibbon; i++) {
                const particleIndex = ribbonIndex * particlesPerRibbon + i;
                if (particleIndex >= this.particleCount) break;

                const t = i / particlesPerRibbon;
                const particle = this.particles[particleIndex];

                particle.position.lerpVectors(start, target, t);
                particle.velocity.copy(target).sub(start).normalize().multiplyScalar(0.1);

                this.dummy.position.copy(particle.position);
                this.dummy.scale.set(0.5, 0.5, 0.5);
                this.dummy.updateMatrix();
                this.instancedMesh.setMatrixAt(particleIndex, this.dummy.matrix);
            }
        });

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Form compliance sigil (Phase 5: Computation Storm)
     */
    public formSigil(center: THREE.Vector3, radius: number): void {
        // Create a circular pattern with 4 quadrants (brand colors)
        const pointsPerQuadrant = Math.floor(this.particleCount / 4);

        for (let i = 0; i < this.particleCount; i++) {
            const quadrant = Math.floor(i / pointsPerQuadrant);
            const angleInQuadrant = (i % pointsPerQuadrant) / pointsPerQuadrant;
            const angle = (quadrant * Math.PI / 2) + (angleInQuadrant * Math.PI / 2);

            const r = radius * (0.5 + Math.random() * 0.5);
            const particle = this.particles[i];

            particle.position.set(
                center.x + Math.cos(angle) * r,
                center.y + (Math.random() - 0.5) * 0.5,
                center.z + Math.sin(angle) * r
            );

            this.dummy.position.copy(particle.position);
            this.dummy.scale.set(0.8, 0.8, 0.8);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Update particle system
     */
    public update(deltaTime: number): void {
        for (let i = 0; i < this.particleCount; i++) {
            const particle = this.particles[i];
            particle.position.add(particle.velocity.clone().multiplyScalar(deltaTime));

            this.dummy.position.copy(particle.position);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }

        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Hide all particles
     */
    public hideAll(): void {
        for (let i = 0; i < this.particleCount; i++) {
            this.dummy.scale.set(0, 0, 0);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(i, this.dummy.matrix);
        }
        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Get mesh for scene addition
     */
    public getMesh(): THREE.InstancedMesh {
        return this.instancedMesh;
    }
}
