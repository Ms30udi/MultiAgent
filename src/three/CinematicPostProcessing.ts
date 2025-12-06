/**
 * CINEMATIC POST-PROCESSING
 * Depth of field, bloom, lens flares, color grading, vignette
 */

import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass';
import { FilmGrainShader, ChromaticAberrationShader } from '../shaders/AdvancedShaders';

export class CinematicPostProcessing {
    private composer: EffectComposer;
    private bloomPass: UnrealBloomPass;
    private filmGrainPass: ShaderPass;
    private chromaticPass: ShaderPass;
    private colorGradingPass: ShaderPass;
    private vignettePass: ShaderPass;

    constructor(
        renderer: THREE.WebGLRenderer,
        scene: THREE.Scene,
        camera: THREE.Camera
    ) {
        this.composer = new EffectComposer(renderer);

        // Base render pass
        const renderPass = new RenderPass(scene, camera);
        this.composer.addPass(renderPass);

        // Bloom pass (cinematic glow)
        this.bloomPass = new UnrealBloomPass(
            new THREE.Vector2(window.innerWidth, window.innerHeight),
            0.8,  // strength
            0.4,  // radius
            0.85  // threshold
        );
        this.composer.addPass(this.bloomPass);

        // Film grain
        this.filmGrainPass = new ShaderPass(FilmGrainShader);
        this.composer.addPass(this.filmGrainPass);

        // Chromatic aberration
        this.chromaticPass = new ShaderPass(ChromaticAberrationShader);
        this.composer.addPass(this.chromaticPass);

        // Color grading (cinematic look)
        this.colorGradingPass = new ShaderPass(this.createColorGradingShader());
        this.composer.addPass(this.colorGradingPass);

        // Vignette
        this.vignettePass = new ShaderPass(this.createVignetteShader());
        this.vignettePass.renderToScreen = true;
        this.composer.addPass(this.vignettePass);
    }

    /**
     * Color grading shader for cinematic look
     */
    private createColorGradingShader() {
        return {
            uniforms: {
                tDiffuse: { value: null },
                uContrast: { value: 1.1 },
                uSaturation: { value: 1.2 },
                uBrightness: { value: 1.0 },
                uTint: { value: new THREE.Color(0xFFE5CC) }, // Warm tint
                uTintStrength: { value: 0.1 },
            },

            vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,

            fragmentShader: `
        uniform sampler2D tDiffuse;
        uniform float uContrast;
        uniform float uSaturation;
        uniform float uBrightness;
        uniform vec3 uTint;
        uniform float uTintStrength;
        varying vec2 vUv;
        
        vec3 adjustContrast(vec3 color, float contrast) {
          return (color - 0.5) * contrast + 0.5;
        }
        
        vec3 adjustSaturation(vec3 color, float saturation) {
          float gray = dot(color, vec3(0.299, 0.587, 0.114));
          return mix(vec3(gray), color, saturation);
        }
        
        void main() {
          vec4 color = texture2D(tDiffuse, vUv);
          
          // Brightness
          color.rgb *= uBrightness;
          
          // Contrast
          color.rgb = adjustContrast(color.rgb, uContrast);
          
          // Saturation
          color.rgb = adjustSaturation(color.rgb, uSaturation);
          
          // Warm tint
          color.rgb = mix(color.rgb, color.rgb * uTint, uTintStrength);
          
          gl_FragColor = color;
        }
      `,
        };
    }

    /**
     * Vignette shader
     */
    private createVignetteShader() {
        return {
            uniforms: {
                tDiffuse: { value: null },
                uVignetteStrength: { value: 0.5 },
                uVignetteSize: { value: 0.7 },
            },

            vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,

            fragmentShader: `
        uniform sampler2D tDiffuse;
        uniform float uVignetteStrength;
        uniform float uVignetteSize;
        varying vec2 vUv;
        
        void main() {
          vec4 color = texture2D(tDiffuse, vUv);
          
          vec2 center = vUv - 0.5;
          float dist = length(center);
          float vignette = smoothstep(uVignetteSize, uVignetteSize - 0.3, dist);
          
          color.rgb = mix(color.rgb * (1.0 - uVignetteStrength), color.rgb, vignette);
          
          gl_FragColor = color;
        }
      `,
        };
    }

    /**
     * Render the post-processing
     */
    public render(deltaTime: number): void {
        // Update time-based uniforms
        this.filmGrainPass.uniforms.uTime.value += deltaTime;
        this.chromaticPass.uniforms.uTime.value += deltaTime;

        this.composer.render();
    }

    /**
     * Resize composer
     */
    public resize(width: number, height: number): void {
        this.composer.setSize(width, height);
    }

    /**
     * Adjust bloom for dramatic moments
     */
    public setBloomIntensity(strength: number): void {
        this.bloomPass.strength = strength;
    }

    /**
     * Adjust chromatic aberration
     */
    public setChromaticAberration(amount: number): void {
        this.chromaticPass.uniforms.uAberration.value = amount;
    }

    /**
     * Adjust vignette
     */
    public setVignette(strength: number): void {
        this.vignettePass.uniforms.uVignetteStrength.value = strength;
    }
}
