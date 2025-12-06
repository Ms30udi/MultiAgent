/**
 * LIGHTNING DATA STREAMS
 * Electric arcs showing data flow between agents and core
 */

import * as THREE from 'three';

export class LightningStream {
    private lines: THREE.Line[] = [];
    private material: THREE.LineBasicMaterial;
    public group: THREE.Group;

    constructor() {
        this.group = new THREE.Group();
        this.group.name = 'LightningStreams';

        this.material = new THREE.LineBasicMaterial({
            color: 0x00D9FF,
            transparent: true,
            opacity: 0.8,
            blending: THREE.AdditiveBlending,
        });
    }

    /**
     * Create lightning bolt between two points
     */
    public createBolt(start: THREE.Vector3, end: THREE.Vector3, segments: number = 10): THREE.Line {
        const points: THREE.Vector3[] = [];

        // Start point
        points.push(start.clone());

        // Generate jagged path
        for (let i = 1; i < segments; i++) {
            const t = i / segments;
            const midPoint = new THREE.Vector3().lerpVectors(start, end, t);

            // Add randomness perpendicular to the line
            const direction = new THREE.Vector3().subVectors(end, start).normalize();
            const perpendicular = new THREE.Vector3(-direction.y, direction.x, 0).normalize();

            const offset = (Math.random() - 0.5) * 0.3 * (1 - Math.abs(t - 0.5) * 2);
            midPoint.add(perpendicular.multiplyScalar(offset));

            points.push(midPoint);
        }

        // End point
        points.push(end.clone());

        const geometry = new THREE.BufferGeometry().setFromPoints(points);
        const line = new THREE.Line(geometry, this.material.clone());

        this.lines.push(line);
        this.group.add(line);

        return line;
    }

    /**
     * Animate lightning bolt with flickering
     */
    public animateBolt(line: THREE.Line, duration: number = 0.5): void {
        const material = line.material as THREE.LineBasicMaterial;

        // Flicker effect
        const flickerInterval = setInterval(() => {
            material.opacity = Math.random() * 0.6 + 0.4;
        }, 50);

        setTimeout(() => {
            clearInterval(flickerInterval);
            this.removeBolt(line);
        }, duration * 1000);
    }

    /**
     * Create data stream effect (multiple sequential bolts)
     */
    public createDataStream(start: THREE.Vector3, end: THREE.Vector3, count: number = 5): void {
        for (let i = 0; i < count; i++) {
            setTimeout(() => {
                const bolt = this.createBolt(start, end);
                this.animateBolt(bolt, 0.3);
            }, i * 100);
        }
    }

    /**
     * Remove a lightning bolt
     */
    private removeBolt(line: THREE.Line): void {
        this.group.remove(line);
        line.geometry.dispose();
        (line.material as THREE.Material).dispose();

        const index = this.lines.indexOf(line);
        if (index > -1) {
            this.lines.splice(index, 1);
        }
    }

    /**
     * Clear all lightning bolts
     */
    public clearAll(): void {
        this.lines.forEach(line => {
            this.group.remove(line);
            line.geometry.dispose();
            (line.material as THREE.Material).dispose();
        });
        this.lines = [];
    }
}
