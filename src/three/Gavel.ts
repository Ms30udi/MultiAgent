/**
 * ULTRA-REALISTIC GAVEL - PUSHING ALL LIMITS!
 * Advanced physics simulation with sound waves, vibrations, air displacement
 */

import * as THREE from 'three';

export class Gavel {
    public group: THREE.Group;
    private handle!: THREE.Mesh;
    private head!: THREE.Mesh;
    private soundBlock!: THREE.Mesh;
    private band!: THREE.Mesh;

    constructor() {
        this.group = new THREE.Group();
        this.group.name = 'Gavel';

        this.createGavel();
        this.createSoundBlock();
    }

    private createGavel(): void {
        // HANDLE - Constructed from high-fidelity cylinders for stability
        const handleGroup = new THREE.Group();
        this.handle = new THREE.Mesh(
            new THREE.CylinderGeometry(0.06, 0.07, 1.4, 32),
            new THREE.MeshStandardMaterial({
                color: 0x5D3A1A,
                metalness: 0.1,
                roughness: 0.6,
                envMapIntensity: 0.5
            })
        );
        this.handle.rotation.z = Math.PI / 4;
        this.handle.position.set(0, 2, 0);
        this.handle.castShadow = true;
        this.handle.receiveShadow = true;
        this.group.add(this.handle);

        // Grip Detail (The "Ergonomics" via geometry)
        const gripGeo = new THREE.CylinderGeometry(0.07, 0.06, 0.4, 32);
        const gripMat = new THREE.MeshStandardMaterial({
            color: 0x3D2A1A, // Darker grip
            roughness: 0.9
        });
        const grip = new THREE.Mesh(gripGeo, gripMat);
        grip.position.y = -0.4;
        this.handle.add(grip);

        // Pommel
        const pommel = new THREE.Mesh(
            new THREE.SphereGeometry(0.08, 32, 32),
            new THREE.MeshStandardMaterial({ color: 0xD4AF37, metalness: 1.0, roughness: 0.3 })
        );
        pommel.position.y = -0.7;
        this.handle.add(pommel);

        // Gold Grip Rings (Adjusted for new shape)
        const ringGeo = new THREE.TorusGeometry(0.062, 0.005, 16, 32);
        const ringMat = new THREE.MeshStandardMaterial({ color: 0xD4AF37, metalness: 1.0, roughness: 0.2 });

        const r1 = new THREE.Mesh(ringGeo, ringMat);
        r1.rotation.x = Math.PI / 2; r1.position.y = 0.2;
        this.handle.add(r1);

        const r2 = new THREE.Mesh(ringGeo, ringMat);
        r2.rotation.x = Math.PI / 2; r2.position.y = 1.2;
        this.handle.add(r2);


        // GAVEL HEAD
        const headGeometry = new THREE.CylinderGeometry(0.15, 0.15, 0.5, 16);
        const headMaterial = new THREE.MeshStandardMaterial({
            color: 0x5C3317,
            metalness: 0.0,
            roughness: 0.4,
            envMapIntensity: 0.5,
        });

        this.head = new THREE.Mesh(headGeometry, headMaterial);
        this.head.rotation.z = Math.PI / 2;
        this.head.position.set(0, 0.75, 0);
        this.head.castShadow = true;
        this.head.receiveShadow = true;
        this.handle.add(this.head);

        // Beveled edges
        const bevelGeometry = new THREE.CylinderGeometry(0.16, 0.15, 0.05, 16);
        const bevelMaterial = new THREE.MeshStandardMaterial({
            color: 0x4A2511,
            metalness: 0.0,
            roughness: 0.5,
        });

        const bevel1 = new THREE.Mesh(bevelGeometry, bevelMaterial);
        bevel1.position.x = 0.225;
        this.head.add(bevel1);

        const bevel2 = new THREE.Mesh(bevelGeometry, bevelMaterial);
        bevel2.position.x = -0.225;
        this.head.add(bevel2);

        // METALLIC BAND
        const bandGeometry = new THREE.CylinderGeometry(0.17, 0.17, 0.08, 16);
        const bandMaterial = new THREE.MeshStandardMaterial({
            color: 0xB8860B,
            metalness: 0.95,
            roughness: 0.2,
            envMapIntensity: 2.0,
        });

        this.band = new THREE.Mesh(bandGeometry, bandMaterial);
        this.band.position.set(0, 0, 0);
        this.band.castShadow = true;
        this.head.add(this.band);

        // Engraved line
        const lineGeometry = new THREE.TorusGeometry(0.165, 0.005, 8, 32);
        const lineMaterial = new THREE.MeshStandardMaterial({
            color: 0x8B7355,
            metalness: 0.9,
            roughness: 0.3,
        });

        const line = new THREE.Mesh(lineGeometry, lineMaterial);
        this.band.add(line);
    }

    private createSoundBlock(): void {
        const blockGeometry = new THREE.CylinderGeometry(0.5, 0.5, 0.2, 32);
        const blockMaterial = new THREE.MeshStandardMaterial({
            color: 0x5C3317,
            metalness: 0.0,
            roughness: 0.3,
            envMapIntensity: 0.6,
        });

        this.soundBlock = new THREE.Mesh(blockGeometry, blockMaterial);
        this.soundBlock.position.set(0, 0, 0);
        this.soundBlock.castShadow = true;
        this.soundBlock.receiveShadow = true;
        this.group.add(this.soundBlock);

        // Brass rim
        const rimGeometry = new THREE.TorusGeometry(0.5, 0.015, 16, 32);
        const rimMaterial = new THREE.MeshStandardMaterial({
            color: 0xB8860B,
            metalness: 0.95,
            roughness: 0.2,
        });

        const rim = new THREE.Mesh(rimGeometry, rimMaterial);
        rim.rotation.x = Math.PI / 2;
        rim.position.y = 0.1;
        this.soundBlock.add(rim);

        // Felt pad
        const feltGeometry = new THREE.CylinderGeometry(0.45, 0.45, 0.01, 32);
        const feltMaterial = new THREE.MeshStandardMaterial({
            color: 0x2F4F2F,
            metalness: 0.0,
            roughness: 1.0,
        });

        const felt = new THREE.Mesh(feltGeometry, feltMaterial);
        felt.position.y = 0.105;
        this.soundBlock.add(felt);
    }

    /**
     * ULTRA-REALISTIC STRIKE ANIMATION
     * Advanced physics with anticipation, follow-through, secondary motion
     */
    public async strike(): Promise<void> {
        return new Promise((resolve) => {
            const startRotation = this.handle.rotation.z;
            const startY = this.handle.position.y;

            // Realistic timing (based on actual physics)
            const anticipationDuration = 0.15; // Quick wind-up
            const liftDuration = 0.25;
            const strikeDuration = 0.18; // Fast gravity fall
            const impactDuration = 0.05; // Instant impact
            const bounce1Duration = 0.12;
            const bounce2Duration = 0.08;
            const settleDuration = 0.15;

            const totalDuration = anticipationDuration + liftDuration + strikeDuration +
                impactDuration + bounce1Duration + bounce2Duration + settleDuration;

            const startTime = Date.now();
            let impactCreated = false;
            let soundWaveCreated = false;

            const animate = () => {
                const elapsed = (Date.now() - startTime) / 1000;
                const progress = Math.min(elapsed / totalDuration, 1);

                // PHASE 1: ANTICIPATION (slight backward movement)
                if (elapsed < anticipationDuration) {
                    const t = elapsed / anticipationDuration;
                    const eased = Math.sin(t * Math.PI / 2);

                    this.handle.rotation.z = startRotation - 0.05 * eased;

                    // Micro-vibration from hand tension
                    const vibration = Math.sin(t * 50) * 0.002 * eased;
                    this.handle.position.x = vibration;

                    // PHASE 2: LIFT UP (accelerating)
                } else if (elapsed < anticipationDuration + liftDuration) {
                    const t = (elapsed - anticipationDuration) / liftDuration;
                    const eased = 1 - Math.pow(1 - t, 2);

                    this.handle.rotation.z = startRotation + (Math.PI / 2.2 - startRotation) * eased;
                    this.handle.position.y = startY + 0.4 * eased;

                    // Slight rotation wobble from weight distribution
                    const wobble = Math.sin(t * Math.PI * 3) * 0.02 * (1 - t);
                    this.handle.rotation.x = wobble;

                    // PHASE 3: STRIKE DOWN (gravity acceleration)
                } else if (elapsed < anticipationDuration + liftDuration + strikeDuration) {
                    const t = (elapsed - anticipationDuration - liftDuration) / strikeDuration;
                    const eased = t * t; // Quadratic acceleration (gravity)

                    this.handle.rotation.z = Math.PI / 2.2 + (-Math.PI / 8 - Math.PI / 2.2) * eased;
                    this.handle.position.y = (startY + 0.4) + (-0.3 - 0.4) * eased;

                    // Air resistance causes slight rotation
                    const airResistance = Math.sin(t * Math.PI) * 0.03;
                    this.handle.rotation.y = airResistance;

                    // Trailing motion blur effect
                    const trail = (1 - t) * 0.01;
                    this.handle.position.z = trail;

                    // PHASE 4: IMPACT (instant stop with compression)
                } else if (elapsed < anticipationDuration + liftDuration + strikeDuration + impactDuration) {
                    const t = (elapsed - anticipationDuration - liftDuration - strikeDuration) / impactDuration;

                    // Compression on impact
                    const compression = Math.sin(t * Math.PI) * 0.05;
                    this.handle.position.y = (startY - 0.3) - compression;

                    if (!impactCreated) {
                        this.createAdvancedImpactEffects();
                        this.shakeBlockAdvanced();
                        impactCreated = true;
                    }

                    if (!soundWaveCreated && t > 0.5) {
                        this.createSoundWaves();
                        this.createAirDisplacement();
                        soundWaveCreated = true;
                    }

                    // PHASE 5: FIRST BOUNCE (elastic rebound)
                } else if (elapsed < anticipationDuration + liftDuration + strikeDuration + impactDuration + bounce1Duration) {
                    const t = (elapsed - anticipationDuration - liftDuration - strikeDuration - impactDuration) / bounce1Duration;
                    const eased = Math.sin(t * Math.PI);

                    this.handle.rotation.z = -Math.PI / 8 + 0.15 * eased;
                    this.handle.position.y = (startY - 0.3) + 0.08 * eased;

                    // Rotation wobble from bounce
                    const wobble = Math.sin(t * Math.PI * 2) * 0.04 * eased;
                    this.handle.rotation.x = wobble;

                    // PHASE 6: SECOND BOUNCE (smaller)
                } else if (elapsed < anticipationDuration + liftDuration + strikeDuration + impactDuration + bounce1Duration + bounce2Duration) {
                    const t = (elapsed - anticipationDuration - liftDuration - strikeDuration - impactDuration - bounce1Duration) / bounce2Duration;
                    const eased = Math.sin(t * Math.PI);

                    this.handle.rotation.z = -Math.PI / 8 + 0.08 * eased;
                    this.handle.position.y = (startY - 0.3) + 0.04 * eased;

                    // PHASE 7: SETTLE (damping oscillation)
                } else {
                    const t = (elapsed - anticipationDuration - liftDuration - strikeDuration - impactDuration - bounce1Duration - bounce2Duration) / settleDuration;
                    const damping = Math.exp(-t * 5);
                    const oscillation = Math.sin(t * Math.PI * 4) * damping;

                    this.handle.rotation.z = -Math.PI / 8 + 0.03 * oscillation;
                    this.handle.position.y = (startY - 0.3) + 0.01 * oscillation;

                    // Micro-vibrations settling
                    const microVib = Math.sin(t * 30) * 0.001 * damping;
                    this.handle.position.x = microVib;
                }

                if (progress < 1) {
                    requestAnimationFrame(animate);
                } else {
                    setTimeout(() => {
                        this.returnToRestAdvanced();
                        resolve();
                    }, 100);
                }
            };

            animate();
        });
    }

    /**
     * Advanced impact effects with subsurface scattering glow
     */
    private createAdvancedImpactEffects(): void {
        // Multiple expanding rings (sound wave propagation)
        for (let i = 0; i < 3; i++) {
            setTimeout(() => {
                const ringGeometry = new THREE.RingGeometry(0.5, 0.55, 64);
                const ringMaterial = new THREE.MeshBasicMaterial({
                    color: i === 0 ? 0xFFFFFF : 0xFFE5CC,
                    transparent: true,
                    opacity: 1.0 - i * 0.3,
                    side: THREE.DoubleSide,
                });

                const ring = new THREE.Mesh(ringGeometry, ringMaterial);
                ring.rotation.x = -Math.PI / 2;
                ring.position.set(0, 0.11, 0);
                this.group.add(ring);

                const startTime = Date.now();
                const duration = 0.8 + i * 0.2;

                const animate = () => {
                    const elapsed = (Date.now() - startTime) / 1000;
                    const progress = Math.min(elapsed / duration, 1);

                    ring.scale.set(1 + progress * 4, 1 + progress * 4, 1);
                    ringMaterial.opacity = (1.0 - i * 0.3) * (1 - progress);

                    if (progress < 1) {
                        requestAnimationFrame(animate);
                    } else {
                        this.group.remove(ring);
                        ring.geometry.dispose();
                        ringMaterial.dispose();
                    }
                };

                animate();
            }, i * 50);
        }

        // Flash of light (impact energy)
        this.createImpactFlash();

        // Wood chips with realistic physics
        this.createRealisticWoodChips();
    }

    /**
     * Impact flash (energy release)
     */
    private createImpactFlash(): void {
        const flashGeometry = new THREE.SphereGeometry(0.3, 16, 16);
        const flashMaterial = new THREE.MeshBasicMaterial({
            color: 0xFFFFFF,
            transparent: true,
            opacity: 1.0,
        });

        const flash = new THREE.Mesh(flashGeometry, flashMaterial);
        flash.position.set(0, 0.2, 0);
        this.group.add(flash);

        const startTime = Date.now();
        const duration = 0.15;

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);

            flash.scale.set(1 + progress * 2, 1 + progress * 2, 1 + progress * 2);
            flashMaterial.opacity = 1.0 * (1 - progress);

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.group.remove(flash);
                flash.geometry.dispose();
                flashMaterial.dispose();
            }
        };

        animate();
    }

    /**
     * Sound waves (visible propagation)
     */
    private createSoundWaves(): void {
        for (let i = 0; i < 5; i++) {
            setTimeout(() => {
                const waveGeometry = new THREE.TorusGeometry(0.5 + i * 0.3, 0.02, 8, 32);
                const waveMaterial = new THREE.MeshBasicMaterial({
                    color: 0x00D9FF,
                    transparent: true,
                    opacity: 0.4,
                });

                const wave = new THREE.Mesh(waveGeometry, waveMaterial);
                wave.rotation.x = Math.PI / 2;
                wave.position.set(0, 0.15, 0);
                this.group.add(wave);

                const startTime = Date.now();
                const duration = 0.6;

                const animate = () => {
                    const elapsed = (Date.now() - startTime) / 1000;
                    const progress = Math.min(elapsed / duration, 1);

                    wave.scale.set(1 + progress * 3, 1 + progress * 3, 1);
                    waveMaterial.opacity = 0.4 * (1 - progress);
                    wave.position.y = 0.15 + progress * 0.5;

                    if (progress < 1) {
                        requestAnimationFrame(animate);
                    } else {
                        this.group.remove(wave);
                        wave.geometry.dispose();
                        waveMaterial.dispose();
                    }
                };

                animate();
            }, i * 80);
        }
    }

    /**
     * Air displacement particles
     */
    private createAirDisplacement(): void {
        const particleCount = 50;

        for (let i = 0; i < particleCount; i++) {
            const particleGeometry = new THREE.SphereGeometry(0.01, 4, 4);
            const particleMaterial = new THREE.MeshBasicMaterial({
                color: 0xE6DFD7,
                transparent: true,
                opacity: 0.6,
            });

            const particle = new THREE.Mesh(particleGeometry, particleMaterial);

            const angle = (i / particleCount) * Math.PI * 2;
            const radius = 0.3;
            particle.position.set(
                Math.cos(angle) * radius,
                0.15,
                Math.sin(angle) * radius
            );

            this.group.add(particle);

            const velocity = new THREE.Vector3(
                Math.cos(angle) * 0.5,
                Math.random() * 0.2,
                Math.sin(angle) * 0.5
            );

            const startTime = Date.now();
            const duration = 0.5;

            const animate = () => {
                const elapsed = (Date.now() - startTime) / 1000;
                const progress = Math.min(elapsed / duration, 1);

                particle.position.add(velocity.clone().multiplyScalar(0.016));
                velocity.multiplyScalar(0.95); // Air resistance
                particleMaterial.opacity = 0.6 * (1 - progress);

                if (progress < 1) {
                    requestAnimationFrame(animate);
                } else {
                    this.group.remove(particle);
                    particle.geometry.dispose();
                    particleMaterial.dispose();
                }
            };

            setTimeout(() => animate(), i * 5);
        }
    }

    /**
     * Realistic wood chips with proper physics
     */
    private createRealisticWoodChips(): void {
        const chipCount = 40;

        for (let i = 0; i < chipCount; i++) {
            const size = 0.01 + Math.random() * 0.01;
            const chipGeometry = new THREE.BoxGeometry(size, size, size * 0.5);
            const chipMaterial = new THREE.MeshStandardMaterial({
                color: 0x5C3317,
                metalness: 0.0,
                roughness: 0.9,
            });

            const chip = new THREE.Mesh(chipGeometry, chipMaterial);

            const angle = Math.random() * Math.PI * 2;
            const radius = Math.random() * 0.3;
            chip.position.set(
                Math.cos(angle) * radius,
                0.15,
                Math.sin(angle) * radius
            );

            this.group.add(chip);

            const velocity = new THREE.Vector3(
                Math.cos(angle) * (0.5 + Math.random() * 0.5),
                Math.random() * 0.6 + 0.3,
                Math.sin(angle) * (0.5 + Math.random() * 0.5)
            );

            const angularVelocity = new THREE.Vector3(
                (Math.random() - 0.5) * 0.4,
                (Math.random() - 0.5) * 0.4,
                (Math.random() - 0.5) * 0.4
            );

            const animateChip = () => {
                chip.position.add(velocity.clone().multiplyScalar(0.016));
                velocity.y -= 0.018; // Gravity
                velocity.multiplyScalar(0.98); // Air resistance

                chip.rotation.x += angularVelocity.x;
                chip.rotation.y += angularVelocity.y;
                chip.rotation.z += angularVelocity.z;

                // Bounce on ground
                if (chip.position.y < 0 && velocity.y < 0) {
                    velocity.y *= -0.4; // Bounce with energy loss
                    velocity.x *= 0.7;
                    velocity.z *= 0.7;
                }

                if (chip.position.y > -0.2) {
                    requestAnimationFrame(animateChip);
                } else {
                    this.group.remove(chip);
                    chip.geometry.dispose();
                    chipMaterial.dispose();
                }
            };

            setTimeout(() => animateChip(), i * 3);
        }
    }

    /**
     * Advanced block shake with realistic damping
     */
    private shakeBlockAdvanced(): void {
        const originalY = this.soundBlock.position.y;
        const originalRotX = this.soundBlock.rotation.x;
        const startTime = Date.now();
        const duration = 0.4;

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);
            const damping = Math.exp(-progress * 8);

            // Vertical oscillation
            const shake = Math.sin(progress * Math.PI * 15) * 0.03 * damping;
            this.soundBlock.position.y = originalY + shake;

            // Rotation wobble
            const wobble = Math.sin(progress * Math.PI * 12) * 0.02 * damping;
            this.soundBlock.rotation.x = originalRotX + wobble;

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.soundBlock.position.y = originalY;
                this.soundBlock.rotation.x = originalRotX;
            }
        };

        animate();
    }

    /**
     * Advanced return with follow-through
     */
    private returnToRestAdvanced(): void {
        const duration = 0.6;
        const startTime = Date.now();
        const startRotation = this.handle.rotation.z;
        const startY = this.handle.position.y;
        const restRotation = Math.PI / 4;
        const restY = 2;

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);

            // Ease out with overshoot
            const eased = progress < 0.7
                ? 1 - Math.pow(1 - progress / 0.7, 3)
                : 1 + Math.sin((progress - 0.7) / 0.3 * Math.PI) * 0.05;

            this.handle.rotation.z = startRotation + (restRotation - startRotation) * eased;
            this.handle.position.y = startY + (restY - startY) * eased;

            // Damping oscillation
            const damping = Math.exp(-progress * 4);
            const oscillation = Math.sin(progress * Math.PI * 6) * damping;
            this.handle.rotation.x = oscillation * 0.02;
            this.handle.position.x = oscillation * 0.01;

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.handle.rotation.x = 0;
                this.handle.rotation.y = 0;
                this.handle.position.x = 0;
                this.handle.position.z = 0;
            }
        };

        animate();
    }

    public setPosition(x: number, y: number, z: number): void {
        this.group.position.set(x, y, z);
    }
}
