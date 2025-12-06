import * as THREE from 'three';

export class LiquidBackground extends THREE.Mesh {
    private shaderMaterial: THREE.ShaderMaterial;
    private startTime: number;

    constructor() {
        // Large plane to cover background behind 3D elements
        const geometry = new THREE.PlaneGeometry(80, 50);

        const material = new THREE.ShaderMaterial({
            uniforms: {
                time: { value: 0 },
                colorA: { value: new THREE.Color(0x020405) }, // Almost Black
                colorB: { value: new THREE.Color(0x0bd1d1) }, // Cyan/Teal Glow
            },
            vertexShader: `
                varying vec2 vUv;
                void main() {
                    vUv = uv;
                    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
                }
            `,
            fragmentShader: `
                uniform float time;
                uniform vec3 colorA;
                uniform vec3 colorB;
                varying vec2 vUv;

                void main() {
                    vec2 p = vUv * 8.0 - vec2(4.0);
                    float t = time * 0.2;
                    
                    // Organic morphing liquid math
                    float i = p.x;
                    float j = p.y;
                    
                    // Layered sine waves for fluid motion
                    for(int n=1; n<4; n++){
                        float speed = t * (1.0 + float(n)*0.1);
                        i = p.x + cos(speed - i) + sin(speed + j);
                        j = p.y + sin(speed - j) + cos(speed + i);
                    }
                    
                    // Pattern intensity
                    float val = cos(j + i);
                    val = smoothstep(0.0, 1.0, val); 
                    
                    // Color mixing with darker base
                    vec3 color = mix(colorA, colorB, val * 0.15); // Subtle deep liquid
                    
                    // Heavy Vignette for cinematic focus
                    float dist = distance(vUv, vec2(0.5));
                    float vignette = smoothstep(0.8, 0.2, dist);
                    color *= vignette;
                    
                    gl_FragColor = vec4(color, 1.0);
                }
            `,
            depthWrite: false, // Don't block other objects
            transparent: true,
        });

        super(geometry, material);
        this.shaderMaterial = material;
        this.startTime = Date.now();
        this.position.z = -12; // Far background
        this.name = 'LiquidBackground';
    }

    public update(deltaTime: number): void {
        const time = (Date.now() - this.startTime) * 0.001;
        this.shaderMaterial.uniforms.time.value = time;
    }
}
