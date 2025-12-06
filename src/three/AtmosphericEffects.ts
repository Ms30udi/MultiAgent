/**
 * ATMOSPHERIC EFFECTS
 * Dust particles, light rays, volumetric fog for cinematic depth
 */

import * as THREE from 'three';

export class AtmosphericEffects {
    public group: THREE.Group;
    private dustParticles: THREE.Points;
    private lightRays: THREE.Mesh[] = [];
    private volumetricFog: THREE.Mesh;

    constructor() {
        this.group = new THREE.Group();
        this.group.name = 'AtmosphericEffects';

        this.createDustParticles();
        this.createLightRays();
        this.createVolumetricFog();
    }

    /**
     * Floating dust particles (like in courtroom with sunlight)
     */
    private createDustParticles(): void {
        const particleCount = 500;
        const geometry = new THREE.BufferGeometry();
        const positions = new Float32Array(particleCount * 3);
        const sizes = new Float32Array(particleCount);

        for (let i = 0; i < particleCount; i++) {
            positions[i * 3] = (Math.random() - 0.5) * 20;
            positions[i * 3 + 1] = Math.random() * 10;
            positions[i * 3 + 2] = (Math.random() - 0.5) * 20;

            sizes[i] = Math.random() * 0.05 + 0.02;
        }

        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        const material = new THREE.PointsMaterial({
            size: 0.05,
            color: 0xE6DFD7,
            transparent: true,
            opacity: 0.3,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
        });

        this.dustParticles = new THREE.Points(geometry, material);
        this.group.add(this.dustParticles);
    }

    /**
     * Volumetric light rays (god rays)
     */
    private createLightRays(): void {
        const rayCount = 5;

        for (let i = 0; i < rayCount; i++) {
            const geometry = new THREE.CylinderGeometry(0.1, 0.5, 10, 8, 1, true);
            const material = new THREE.MeshBasicMaterial({
                color: 0xFFB84D,
                transparent: true,
                opacity: 0.1,
                side: THREE.DoubleSide,
                blending: THREE.AdditiveBlending,
                depthWrite: false,
            });

            const ray = new THREE.Mesh(geometry, material);
            ray.position.set(
                (Math.random() - 0.5) * 10,
                5,
                (Math.random() - 0.5) * 10
            );
            ray.rotation.x = Math.PI / 2 + (Math.random() - 0.5) * 0.3;
            ray.rotation.z = Math.random() * Math.PI * 2;

            this.lightRays.push(ray);
            this.group.add(ray);
        }
    }

    /**
     * Volumetric fog plane
     */
    private createVolumetricFog(): void {
        const geometry = new THREE.PlaneGeometry(30, 30);
        const material = new THREE.MeshBasicMaterial({
            color: 0x1F3E43,
            transparent: true,
            opacity: 0.05,
            side: THREE.DoubleSide,
            blending: THREE.NormalBlending,
            depthWrite: false,
        });

        this.volumetricFog = new THREE.Mesh(geometry, material);
        this.volumetricFog.rotation.x = -Math.PI / 2;
        this.volumetricFog.position.y = 0.1;
        this.group.add(this.volumetricFog);
    }

    /**
     * Animate dust particles
     */
    public update(deltaTime: number): void {
        // Slowly drift dust particles
        const positions = this.dustParticles.geometry.attributes.position.array as Float32Array;

        for (let i = 0; i < positions.length; i += 3) {
            positions[i + 1] += deltaTime * 0.1; // Drift upward

            // Reset if too high
            if (positions[i + 1] > 10) {
                positions[i + 1] = 0;
            }

            // Gentle horizontal drift
            positions[i] += Math.sin(Date.now() * 0.001 + i) * deltaTime * 0.05;
            positions[i + 2] += Math.cos(Date.now() * 0.001 + i) * deltaTime * 0.05;
        }

        this.dustParticles.geometry.attributes.position.needsUpdate = true;

        // Animate light rays
        this.lightRays.forEach((ray, index) => {
            ray.material.opacity = 0.1 + Math.sin(Date.now() * 0.001 + index) * 0.05;
        });
    }

    /**
     * Intensify atmospheric effects
     */
    public intensify(intensity: number): void {
        this.dustParticles.material.opacity = 0.3 * intensity;
        this.lightRays.forEach(ray => {
            ray.material.opacity = 0.1 * intensity;
        });
        this.volumetricFog.material.opacity = 0.05 * intensity;
    }
}
