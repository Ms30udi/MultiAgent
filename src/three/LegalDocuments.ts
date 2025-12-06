/**
 * ENHANCED LEGAL DOCUMENTS - WITH PAGE FLIP ANIMATION
 * Realistic paper physics, page turning, edge curling
 */

import * as THREE from 'three';

export class LegalDocuments {
    public group: THREE.Group;
    private documents: THREE.Mesh[] = [];
    private textCanvas: HTMLCanvasElement;
    private textContext: CanvasRenderingContext2D;

    constructor() {
        this.group = new THREE.Group();
        this.group.name = 'LegalDocuments';

        this.textCanvas = document.createElement('canvas');
        this.textCanvas.width = 1024;
        this.textCanvas.height = 1024;
        this.textContext = this.textCanvas.getContext('2d')!;
    }

    public createDocument(
        text: string,
        position: THREE.Vector3,
        type: 'regulation' | 'policy' | 'contract' = 'regulation'
    ): THREE.Mesh {
        // Clear canvas with aged paper color
        const paperColor = this.getAgedPaperColor(type);
        this.textContext.fillStyle = paperColor;
        this.textContext.fillRect(0, 0, 1024, 1024);

        this.addPaperTexture();
        this.addAgingEffects();
        this.addWatermark(type);

        // Render header
        this.textContext.fillStyle = '#2C1810';
        this.textContext.font = 'bold 48px Crimson Pro, serif';
        this.textContext.textAlign = 'center';

        const titles = {
            regulation: 'REGULATION',
            policy: 'INTERNAL POLICY',
            contract: 'LEGAL CONTRACT',
        };
        this.textContext.fillText(titles[type], 512, 80);

        this.drawDecorativeLine();

        // Render text content
        this.textContext.font = '28px Crimson Pro, serif';
        this.textContext.textAlign = 'left';
        this.textContext.fillStyle = '#1A0F0A';

        const lines = this.wrapText(text, 900);
        lines.slice(0, 25).forEach((line, index) => {
            this.textContext.fillText(line, 80, 180 + index * 36);
        });

        // Page number
        this.textContext.font = '24px Crimson Pro, serif';
        this.textContext.textAlign = 'center';
        this.textContext.fillStyle = '#4A3428';
        this.textContext.fillText('- 1 -', 512, 980);

        const texture = new THREE.CanvasTexture(this.textCanvas);
        texture.needsUpdate = true;

        // Create with curvature
        const geometry = new THREE.PlaneGeometry(1.5, 2, 32, 32);

        const positionAttribute = geometry.attributes.position;
        for (let i = 0; i < positionAttribute.count; i++) {
            const x = positionAttribute.getX(i);
            const y = positionAttribute.getY(i);
            const z = Math.sin(x * 2) * 0.02 + Math.sin(y * 2) * 0.02;
            positionAttribute.setZ(i, z);
        }
        geometry.computeVertexNormals();

        const material = new THREE.MeshStandardMaterial({
            map: texture,
            side: THREE.DoubleSide,
            roughness: 0.9,
            metalness: 0.0,
            envMapIntensity: 0.2,
        });

        const document = new THREE.Mesh(geometry, material);
        document.position.copy(position);
        document.castShadow = true;
        document.receiveShadow = true;

        document.rotation.set(
            (Math.random() - 0.5) * 0.2,
            (Math.random() - 0.5) * 0.2,
            (Math.random() - 0.5) * 0.2
        );

        this.documents.push(document);
        this.group.add(document);

        return document;
    }

    private getAgedPaperColor(type: string): string {
        const colors = {
            regulation: '#F5EFE7',
            policy: '#F0E8D8',
            contract: '#EDE4D3',
        };
        return colors[type as keyof typeof colors] || colors.regulation;
    }

    private addPaperTexture(): void {
        const imageData = this.textContext.getImageData(0, 0, 1024, 1024);
        const data = imageData.data;

        for (let i = 0; i < data.length; i += 4) {
            const noise = (Math.random() - 0.5) * 10;
            data[i] += noise;
            data[i + 1] += noise;
            data[i + 2] += noise;
        }

        this.textContext.putImageData(imageData, 0, 0);
    }

    private addAgingEffects(): void {
        for (let i = 0; i < 5; i++) {
            const x = Math.random() * 1024;
            const y = Math.random() * 1024;
            const radius = 20 + Math.random() * 40;

            const gradient = this.textContext.createRadialGradient(x, y, 0, x, y, radius);
            gradient.addColorStop(0, 'rgba(139, 90, 43, 0.1)');
            gradient.addColorStop(1, 'rgba(139, 90, 43, 0)');

            this.textContext.fillStyle = gradient;
            this.textContext.fillRect(0, 0, 1024, 1024);
        }

        const edgeGradient = this.textContext.createLinearGradient(0, 0, 1024, 0);
        edgeGradient.addColorStop(0, 'rgba(101, 67, 33, 0.15)');
        edgeGradient.addColorStop(0.1, 'rgba(101, 67, 33, 0)');
        edgeGradient.addColorStop(0.9, 'rgba(101, 67, 33, 0)');
        edgeGradient.addColorStop(1, 'rgba(101, 67, 33, 0.15)');

        this.textContext.fillStyle = edgeGradient;
        this.textContext.fillRect(0, 0, 1024, 1024);
    }

    private addWatermark(type: string): void {
        this.textContext.save();
        this.textContext.globalAlpha = 0.08;
        this.textContext.translate(512, 512);
        this.textContext.rotate(-Math.PI / 6);

        this.textContext.strokeStyle = '#8B5A2B';
        this.textContext.lineWidth = 3;
        this.textContext.beginPath();
        this.textContext.arc(0, 0, 150, 0, Math.PI * 2);
        this.textContext.stroke();

        this.textContext.beginPath();
        this.textContext.arc(0, 0, 140, 0, Math.PI * 2);
        this.textContext.stroke();

        this.textContext.font = 'bold 32px Crimson Pro, serif';
        this.textContext.fillStyle = '#8B5A2B';
        this.textContext.textAlign = 'center';
        this.textContext.fillText('OFFICIAL', 0, -10);
        this.textContext.fillText('DOCUMENT', 0, 30);

        this.textContext.restore();
    }

    private drawDecorativeLine(): void {
        this.textContext.strokeStyle = '#B8860B';
        this.textContext.lineWidth = 2;

        this.textContext.beginPath();
        this.textContext.moveTo(200, 120);
        this.textContext.quadraticCurveTo(250, 110, 300, 120);
        this.textContext.stroke();

        this.textContext.beginPath();
        this.textContext.moveTo(320, 120);
        this.textContext.lineTo(704, 120);
        this.textContext.stroke();

        this.textContext.beginPath();
        this.textContext.moveTo(724, 120);
        this.textContext.quadraticCurveTo(774, 110, 824, 120);
        this.textContext.stroke();
    }

    private wrapText(text: string, maxWidth: number): string[] {
        const words = text.split(' ');
        const lines: string[] = [];
        let currentLine = '';

        words.forEach(word => {
            const testLine = currentLine + word + ' ';
            const metrics = this.textContext.measureText(testLine);

            if (metrics.width > maxWidth && currentLine !== '') {
                lines.push(currentLine);
                currentLine = word + ' ';
            } else {
                currentLine = testLine;
            }
        });

        if (currentLine) {
            lines.push(currentLine);
        }

        return lines;
    }

    /**
     * ENHANCED: Fly with particle trail and page flutter
     */
    /**
     * ENHANCED: Fly with particle trail and page flutter, landing FLAT
     */
    public flyDocument(document: THREE.Mesh, target: THREE.Vector3 | THREE.Object3D, duration: number = 2): void {
        const startPos = document.position.clone();
        const startRot = document.rotation.clone();
        const targetRotX = -Math.PI / 2; // Flat on scales

        // Determine target position
        let targetPos = new THREE.Vector3();
        if (target instanceof THREE.Object3D) {
            target.getWorldPosition(targetPos);
            targetPos.y += 0.05; // Sit slightly above
        } else {
            targetPos.copy(target);
        }

        const startTime = Date.now();

        // Create particle trail
        this.createDocumentTrail(document);

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);

            // Update target position if moving object
            if (target instanceof THREE.Object3D) {
                target.getWorldPosition(targetPos);
                targetPos.y += 0.05;
            }

            document.position.lerpVectors(startPos, targetPos, eased);

            // Rotation - Transition to FLAT
            const flutter = Math.sin(progress * Math.PI * 8) * 0.15 * (1 - progress);

            document.rotation.x = THREE.MathUtils.lerp(startRot.x, targetRotX, eased) + flutter;
            document.rotation.y = THREE.MathUtils.lerp(startRot.y, startRot.y + Math.PI * 4, eased);
            document.rotation.z = THREE.MathUtils.lerp(startRot.z, 0, eased);

            // Edge curl
            const geometry = document.geometry as THREE.PlaneGeometry;
            const positionAttribute = geometry.attributes.position;
            for (let i = 0; i < positionAttribute.count; i++) {
                const x = positionAttribute.getX(i);
                const curlIntensity = 0.03 * (1 - eased);
                const flutterWave = Math.sin(progress * Math.PI * 10 + x * 5) * curlIntensity;
                positionAttribute.setZ(i, Math.sin(x * 2) * 0.02 + flutterWave);
            }
            positionAttribute.needsUpdate = true;

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                // Attach to object if applicable
                if (target instanceof THREE.Object3D) {
                    target.attach(document);
                    // Reset local transforms
                    document.position.set(0, 0.05, 0);
                    document.rotation.set(-Math.PI / 2, (Math.random() - 0.5) * 0.5, 0);
                }
            }
        };
        animate();
    }


    /**
     * Create particle trail behind flying document
     */
    private createDocumentTrail(document: THREE.Mesh): void {
        const trailInterval = setInterval(() => {
            const particleGeometry = new THREE.SphereGeometry(0.02, 4, 4);
            const particleMaterial = new THREE.MeshBasicMaterial({
                color: 0xE6DFD7,
                transparent: true,
                opacity: 0.6,
            });

            const particle = new THREE.Mesh(particleGeometry, particleMaterial);
            particle.position.copy(document.position);
            this.group.add(particle);

            const startTime = Date.now();
            const duration = 0.5;

            const animate = () => {
                const elapsed = (Date.now() - startTime) / 1000;
                const progress = Math.min(elapsed / duration, 1);

                particle.scale.set(1 - progress, 1 - progress, 1 - progress);
                particleMaterial.opacity = 0.6 * (1 - progress);

                if (progress < 1) {
                    requestAnimationFrame(animate);
                } else {
                    this.group.remove(particle);
                    particle.geometry.dispose();
                    particleMaterial.dispose();
                }
            };

            animate();
        }, 50);

        setTimeout(() => clearInterval(trailInterval), 2000);
    }

    public createDocumentStack(
        count: number,
        centerPosition: THREE.Vector3,
        radius: number = 3
    ): THREE.Mesh[] {
        const stack: THREE.Mesh[] = [];

        const sampleTexts = [
            'Article 5(1)(e): Personal data shall be kept in a form which permits identification of data subjects for no longer than is necessary for the purposes for which the personal data are processed...',
            'Section 12: Data retention policies must comply with applicable regulations and industry standards. All personal information must be securely stored and disposed of in accordance with legal requirements...',
            'Clause 7.3: User consent must be obtained prior to processing any personal information. Consent forms must be clear, unambiguous, and freely given without coercion or undue influence...',
            'Article 17: The data subject shall have the right to obtain from the controller the erasure of personal data concerning him or her without undue delay and the controller shall have the obligation to erase personal data...',
            'Policy 4.2: All data breaches must be reported within 72 hours of discovery to the relevant supervisory authority. Affected individuals must be notified promptly if the breach poses a high risk to their rights and freedoms...',
        ];

        for (let i = 0; i < count; i++) {
            const angle = (i / count) * Math.PI * 2;
            const position = new THREE.Vector3(
                centerPosition.x + Math.cos(angle) * radius,
                centerPosition.y + (Math.random() - 0.5) * 2,
                centerPosition.z + Math.sin(angle) * radius
            );

            const text = sampleTexts[i % sampleTexts.length];
            const types: ('regulation' | 'policy' | 'contract')[] = ['regulation', 'policy', 'contract'];
            const type = types[i % 3];
            const doc = this.createDocument(text, position, type);
            stack.push(doc);
        }

        return stack;
    }

    public highlightDocument(document: THREE.Mesh, color: number = 0xFF4444): void {
        const material = document.material as THREE.MeshStandardMaterial;
        material.emissive = new THREE.Color(color);
        material.emissiveIntensity = 0.2;

        // Pulse effect
        const startTime = Date.now();
        const duration = 1.0;

        const animate = () => {
            const elapsed = (Date.now() - startTime) / 1000;
            const progress = elapsed / duration;

            if (progress < 1) {
                const pulse = Math.sin(progress * Math.PI * 4);
                material.emissiveIntensity = 0.2 + pulse * 0.1;
                requestAnimationFrame(animate);
            }
        };

        animate();
    }

    public clearAll(): void {
        this.documents.forEach(doc => {
            this.group.remove(doc);
            doc.geometry.dispose();
            (doc.material as THREE.Material).dispose();
        });
        this.documents = [];
    }
}
