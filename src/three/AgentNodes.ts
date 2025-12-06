/**
 * LEXIA Agent Nodes
 * GPU-instanced agent spheres representing the 5 AI agents
 */

import * as THREE from 'three';

export interface AgentNodeData {
    id: number;
    label: string;
    role: string;
    position: THREE.Vector3;
    color: number;
}

export class AgentNodes {
    public instancedMesh: THREE.InstancedMesh;
    private agents: AgentNodeData[] = [];
    private dummy = new THREE.Object3D();

    private readonly AGENT_ROLES = [
        { label: 'Policy Researcher', color: 0x00D9FF },
        { label: 'Clause Matcher', color: 0xB38C6A },
        { label: 'Risk Assessor', color: 0xFF4444 },
        { label: 'Legal Auditor', color: 0xFFB84D },
        { label: 'Report Writer', color: 0x4CAF50 },
    ];

    constructor() {
        const geometry = new THREE.IcosahedronGeometry(0.15, 2);
        const material = new THREE.MeshStandardMaterial({
            metalness: 0.8,
            roughness: 0.2,
            emissiveIntensity: 0.5,
        });

        this.instancedMesh = new THREE.InstancedMesh(
            geometry,
            material,
            this.AGENT_ROLES.length
        );

        this.instancedMesh.name = 'AgentNodes';
        this.initializeAgents();
    }

    private initializeAgents(): void {
        const orbitRadius = 3;
        const angleStep = (Math.PI * 2) / this.AGENT_ROLES.length;

        this.AGENT_ROLES.forEach((role, index) => {
            const angle = angleStep * index;
            const position = new THREE.Vector3(
                Math.cos(angle) * orbitRadius,
                Math.sin(angle * 0.5) * 0.5,
                Math.sin(angle) * orbitRadius
            );

            this.agents.push({
                id: index,
                label: role.label,
                role: role.label,
                position: position.clone(),
                color: role.color,
            });

            // Set initial position (hidden)
            this.dummy.position.copy(position);
            this.dummy.scale.set(0, 0, 0);
            this.dummy.updateMatrix();
            this.instancedMesh.setMatrixAt(index, this.dummy.matrix);

            // Set color
            this.instancedMesh.setColorAt(index, new THREE.Color(role.color));
        });

        this.instancedMesh.instanceMatrix.needsUpdate = true;
        if (this.instancedMesh.instanceColor) {
            this.instancedMesh.instanceColor.needsUpdate = true;
        }
    }

    /**
     * Update agent position and scale
     */
    public updateAgent(
        index: number,
        position: THREE.Vector3,
        scale: number = 1
    ): void {
        if (index < 0 || index >= this.agents.length) return;

        this.dummy.position.copy(position);
        this.dummy.scale.set(scale, scale, scale);
        this.dummy.updateMatrix();
        this.instancedMesh.setMatrixAt(index, this.dummy.matrix);
        this.instancedMesh.instanceMatrix.needsUpdate = true;
    }

    /**
     * Orbit agents around the core
     */
    public orbitAgents(time: number, radius: number = 3): void {
        const angleStep = (Math.PI * 2) / this.agents.length;

        this.agents.forEach((agent, index) => {
            const angle = angleStep * index + time * 0.5;
            const position = new THREE.Vector3(
                Math.cos(angle) * radius,
                Math.sin(angle * 0.5) * 0.5,
                Math.sin(angle) * radius
            );

            this.updateAgent(index, position, 1);
        });
    }

    /**
     * Pulse a specific agent (for activation sequence)
     */
    public pulseAgent(index: number, intensity: number): void {
        if (index < 0 || index >= this.agents.length) return;

        const scale = 1 + intensity * 0.5;
        const agent = this.agents[index];
        this.updateAgent(index, agent.position, scale);
    }

    /**
     * Get agent data
     */
    public getAgents(): AgentNodeData[] {
        return this.agents;
    }

    /**
     * Get instanced mesh for scene addition
     */
    public getMesh(): THREE.InstancedMesh {
        return this.instancedMesh;
    }
}
