/**
 * CINEMATIC CAMERA CONTROLLER
 * Professional camera movements: dolly, crane, tracking, focus pulls
 */

import * as THREE from 'three';
import gsap from 'gsap';

export class CinematicCamera {
    public camera: THREE.PerspectiveCamera;
    private focusTarget: THREE.Vector3;
    private depthOfField: number = 0;

    constructor(camera: THREE.PerspectiveCamera) {
        this.camera = camera;
        this.focusTarget = new THREE.Vector3(0, 1, 0);
    }

    /**
     * DOLLY SHOT - Push in or pull out
     * Like Spielberg's signature move
     */
    public dollyShot(
        targetZ: number,
        duration: number = 2,
        ease: string = 'power2.inOut'
    ): gsap.core.Tween {
        return gsap.to(this.camera.position, {
            z: targetZ,
            duration,
            ease,
        });
    }

    /**
     * CRANE SHOT - Vertical movement
     * Dramatic rise or descent
     */
    public craneShot(
        targetY: number,
        duration: number = 2,
        ease: string = 'power2.inOut'
    ): gsap.core.Tween {
        return gsap.to(this.camera.position, {
            y: targetY,
            duration,
            ease,
        });
    }

    /**
     * TRACKING SHOT - Follow subject
     * Smooth lateral movement
     */
    public trackingShot(
        targetX: number,
        targetZ: number,
        duration: number = 3,
        ease: string = 'power1.inOut'
    ): gsap.core.Tween {
        return gsap.to(this.camera.position, {
            x: targetX,
            z: targetZ,
            duration,
            ease,
        });
    }

    /**
     * ORBIT SHOT - Circle around subject
     * Dramatic 360° reveal
     */
    public orbitShot(
        center: THREE.Vector3,
        radius: number,
        startAngle: number,
        endAngle: number,
        duration: number = 4,
        ease: string = 'power1.inOut'
    ): gsap.core.Tween {
        const angleData = { angle: startAngle };

        return gsap.to(angleData, {
            angle: endAngle,
            duration,
            ease,
            onUpdate: () => {
                this.camera.position.x = center.x + Math.cos(angleData.angle) * radius;
                this.camera.position.z = center.z + Math.sin(angleData.angle) * radius;
                this.camera.lookAt(center);
            },
        });
    }

    /**
     * DUTCH ANGLE - Tilted camera
     * Creates tension and unease
     */
    public dutchAngle(
        tiltAngle: number,
        duration: number = 1,
        ease: string = 'power2.out'
    ): gsap.core.Tween {
        return gsap.to(this.camera.rotation, {
            z: tiltAngle,
            duration,
            ease,
        });
    }

    /**
     * FOCUS PULL - Rack focus effect
     * Shift attention between subjects
     */
    public focusPull(
        newTarget: THREE.Vector3,
        duration: number = 1.5,
        ease: string = 'power2.inOut'
    ): gsap.core.Tween {
        const oldTarget = this.focusTarget.clone();
        const targetData = { progress: 0 };

        return gsap.to(targetData, {
            progress: 1,
            duration,
            ease,
            onUpdate: () => {
                this.focusTarget.lerpVectors(oldTarget, newTarget, targetData.progress);
                this.camera.lookAt(this.focusTarget);
            },
            onComplete: () => {
                this.focusTarget.copy(newTarget);
            },
        });
    }

    /**
     * WHIP PAN - Fast camera rotation
     * Dramatic transition
     */
    public whipPan(
        targetRotationY: number,
        duration: number = 0.3,
        ease: string = 'power4.inOut'
    ): gsap.core.Tween {
        return gsap.to(this.camera.rotation, {
            y: targetRotationY,
            duration,
            ease,
        });
    }

    /**
     * ZOOM - Change field of view
     * Dramatic emphasis
     */
    public zoom(
        targetFOV: number,
        duration: number = 1.5,
        ease: string = 'power2.inOut'
    ): gsap.core.Tween {
        return gsap.to(this.camera, {
            fov: targetFOV,
            duration,
            ease,
            onUpdate: () => {
                this.camera.updateProjectionMatrix();
            },
        });
    }

    /**
     * HANDHELD SHAKE - Realistic camera shake
     * Adds urgency and realism
     */
    public handheldShake(
        intensity: number = 0.02,
        duration: number = 2
    ): gsap.core.Timeline {
        const timeline = gsap.timeline();
        const originalPos = this.camera.position.clone();
        const originalRot = this.camera.rotation.clone();

        const shakeCount = Math.floor(duration * 30); // 30 shakes per second

        for (let i = 0; i < shakeCount; i++) {
            timeline.to(this.camera.position, {
                x: originalPos.x + (Math.random() - 0.5) * intensity,
                y: originalPos.y + (Math.random() - 0.5) * intensity,
                duration: 1 / 30,
                ease: 'none',
            }, i / 30);

            timeline.to(this.camera.rotation, {
                x: originalRot.x + (Math.random() - 0.5) * intensity * 0.5,
                y: originalRot.y + (Math.random() - 0.5) * intensity * 0.5,
                duration: 1 / 30,
                ease: 'none',
            }, i / 30);
        }

        // Return to original position
        timeline.to(this.camera.position, {
            x: originalPos.x,
            y: originalPos.y,
            z: originalPos.z,
            duration: 0.3,
            ease: 'power2.out',
        });

        timeline.to(this.camera.rotation, {
            x: originalRot.x,
            y: originalRot.y,
            z: originalRot.z,
            duration: 0.3,
            ease: 'power2.out',
        }, '-=0.3');

        return timeline;
    }

    /**
     * Set depth of field (for post-processing)
     */
    public setDepthOfField(value: number): void {
        this.depthOfField = value;
    }

    /**
     * Get current focus distance
     */
    public getFocusDistance(): number {
        return this.camera.position.distanceTo(this.focusTarget);
    }
}
