/**
 * ADVANCED SHADERS - Competition-Level Visual Effects
 * Liquid morphing, holographic text, chromatic aberration
 */

import * as THREE from 'three';

/**
 * Liquid Morphing Background Shader
 * Creates flowing, organic background patterns
 */
export const LiquidMorphShader = {
    uniforms: {
        uTime: { value: 0 },
        uColor1: { value: new THREE.Color(0x1F3E43) },
        uColor2: { value: new THREE.Color(0x5B2C36) },
        uColor3: { value: new THREE.Color(0xB38C6A) },
        uSpeed: { value: 0.3 },
        uComplexity: { value: 3.0 },
    },

    vertexShader: `
    varying vec2 vUv;
    varying vec3 vPosition;
    
    void main() {
      vUv = uv;
      vPosition = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,

    fragmentShader: `
    uniform float uTime;
    uniform vec3 uColor1;
    uniform vec3 uColor2;
    uniform vec3 uColor3;
    uniform float uSpeed;
    uniform float uComplexity;
    
    varying vec2 vUv;
    varying vec3 vPosition;
    
    // Noise functions for organic movement
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 permute(vec4 x) { return mod289(((x*34.0)+1.0)*x); }
    vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }
    
    float snoise(vec3 v) {
      const vec2 C = vec2(1.0/6.0, 1.0/3.0);
      const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
      
      vec3 i  = floor(v + dot(v, C.yyy));
      vec3 x0 = v - i + dot(i, C.xxx);
      
      vec3 g = step(x0.yzx, x0.xyz);
      vec3 l = 1.0 - g;
      vec3 i1 = min(g.xyz, l.zxy);
      vec3 i2 = max(g.xyz, l.zxy);
      
      vec3 x1 = x0 - i1 + C.xxx;
      vec3 x2 = x0 - i2 + C.yyy;
      vec3 x3 = x0 - D.yyy;
      
      i = mod289(i);
      vec4 p = permute(permute(permute(
                i.z + vec4(0.0, i1.z, i2.z, 1.0))
              + i.y + vec4(0.0, i1.y, i2.y, 1.0))
              + i.x + vec4(0.0, i1.x, i2.x, 1.0));
      
      float n_ = 0.142857142857;
      vec3 ns = n_ * D.wyz - D.xzx;
      
      vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
      
      vec4 x_ = floor(j * ns.z);
      vec4 y_ = floor(j - 7.0 * x_);
      
      vec4 x = x_ *ns.x + ns.yyyy;
      vec4 y = y_ *ns.x + ns.yyyy;
      vec4 h = 1.0 - abs(x) - abs(y);
      
      vec4 b0 = vec4(x.xy, y.xy);
      vec4 b1 = vec4(x.zw, y.zw);
      
      vec4 s0 = floor(b0)*2.0 + 1.0;
      vec4 s1 = floor(b1)*2.0 + 1.0;
      vec4 sh = -step(h, vec4(0.0));
      
      vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
      vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;
      
      vec3 p0 = vec3(a0.xy, h.x);
      vec3 p1 = vec3(a0.zw, h.y);
      vec3 p2 = vec3(a1.xy, h.z);
      vec3 p3 = vec3(a1.zw, h.w);
      
      vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
      p0 *= norm.x;
      p1 *= norm.y;
      p2 *= norm.z;
      p3 *= norm.w;
      
      vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
      m = m * m;
      return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
    }
    
    void main() {
      vec2 uv = vUv;
      float time = uTime * uSpeed;
      
      // Multi-octave noise for organic flow
      float noise1 = snoise(vec3(uv * 2.0, time * 0.5));
      float noise2 = snoise(vec3(uv * 4.0 + noise1, time * 0.3));
      float noise3 = snoise(vec3(uv * 8.0 + noise2, time * 0.2));
      
      float finalNoise = (noise1 + noise2 * 0.5 + noise3 * 0.25) / 1.75;
      
      // Color mixing based on noise
      vec3 color;
      if (finalNoise < -0.3) {
        color = mix(uColor1, uColor2, (finalNoise + 0.3) / 0.3);
      } else if (finalNoise < 0.3) {
        color = mix(uColor2, uColor3, (finalNoise + 0.3) / 0.6);
      } else {
        color = mix(uColor3, uColor1, (finalNoise - 0.3) / 0.7);
      }
      
      // Add shimmer
      float shimmer = sin(uv.x * 20.0 + time * 2.0) * sin(uv.y * 20.0 + time * 1.5) * 0.1;
      color += shimmer;
      
      // Vignette effect
      float vignette = 1.0 - length(uv - 0.5) * 0.8;
      color *= vignette;
      
      gl_FragColor = vec4(color, 1.0);
    }
  `,
};

/**
 * Holographic Text Shader
 * Creates floating, iridescent text effect
 */
export const HolographicTextShader = {
    uniforms: {
        uTime: { value: 0 },
        uOpacity: { value: 1.0 },
        uGlitchIntensity: { value: 0.0 },
    },

    vertexShader: `
    varying vec2 vUv;
    uniform float uTime;
    
    void main() {
      vUv = uv;
      vec3 pos = position;
      
      // Subtle wave effect
      pos.z += sin(pos.x * 5.0 + uTime * 2.0) * 0.02;
      pos.z += cos(pos.y * 5.0 + uTime * 1.5) * 0.02;
      
      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }
  `,

    fragmentShader: `
    uniform float uTime;
    uniform float uOpacity;
    uniform float uGlitchIntensity;
    varying vec2 vUv;
    
    void main() {
      vec2 uv = vUv;
      
      // Chromatic shift for holographic effect
      float shift = sin(uTime * 3.0 + uv.y * 10.0) * 0.01;
      
      // Rainbow iridescence
      vec3 rainbow;
      rainbow.r = sin(uv.x * 10.0 + uTime * 2.0) * 0.5 + 0.5;
      rainbow.g = sin(uv.x * 10.0 + uTime * 2.0 + 2.094) * 0.5 + 0.5;
      rainbow.b = sin(uv.x * 10.0 + uTime * 2.0 + 4.188) * 0.5 + 0.5;
      
      // Scanlines
      float scanline = sin(uv.y * 200.0 + uTime * 10.0) * 0.1 + 0.9;
      
      // Glitch effect
      float glitch = step(0.98, sin(uTime * 50.0)) * uGlitchIntensity;
      uv.x += glitch * (sin(uTime * 100.0) * 0.1);
      
      vec3 color = rainbow * scanline;
      
      gl_FragColor = vec4(color, uOpacity);
    }
  `,
};

/**
 * Chromatic Aberration Post-Processing Shader
 * Film-grade color separation effect
 */
export const ChromaticAberrationShader = {
    uniforms: {
        tDiffuse: { value: null },
        uAberration: { value: 0.005 },
        uTime: { value: 0 },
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
    uniform float uAberration;
    uniform float uTime;
    varying vec2 vUv;
    
    void main() {
      vec2 uv = vUv;
      vec2 center = vec2(0.5);
      vec2 offset = (uv - center) * uAberration;
      
      // Pulsing aberration
      float pulse = sin(uTime * 2.0) * 0.5 + 0.5;
      offset *= (1.0 + pulse * 0.3);
      
      float r = texture2D(tDiffuse, uv + offset).r;
      float g = texture2D(tDiffuse, uv).g;
      float b = texture2D(tDiffuse, uv - offset).b;
      
      gl_FragColor = vec4(r, g, b, 1.0);
    }
  `,
};

/**
 * Film Grain Shader
 * Adds cinematic texture
 */
export const FilmGrainShader = {
    uniforms: {
        tDiffuse: { value: null },
        uTime: { value: 0 },
        uGrainIntensity: { value: 0.15 },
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
    uniform float uTime;
    uniform float uGrainIntensity;
    varying vec2 vUv;
    
    float random(vec2 co) {
      return fract(sin(dot(co.xy, vec2(12.9898, 78.233))) * 43758.5453);
    }
    
    void main() {
      vec4 color = texture2D(tDiffuse, vUv);
      
      float grain = random(vUv * uTime) * uGrainIntensity;
      color.rgb += grain - uGrainIntensity * 0.5;
      
      gl_FragColor = color;
    }
  `,
};
