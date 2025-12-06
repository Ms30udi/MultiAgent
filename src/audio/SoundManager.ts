/**
 * LEXIA Sound Manager
 * Procedural Audio Generation using Web Audio API
 * No external assets required - pure code synthesis
 */

export class SoundManager {
    private context: AudioContext;
    private masterGain: GainNode;
    private robotOscillators: OscillatorNode[] = [];
    private isMuted: boolean = false;

    constructor() {
        // Initialize Audio Context
        this.context = new (window.AudioContext || (window as any).webkitAudioContext)();
        this.masterGain = this.context.createGain();
        this.masterGain.gain.value = 0.3; // Master volume
        this.masterGain.connect(this.context.destination);
    }

    /**
     * Unlock audio context (browser requirement)
     */
    public async resume(): Promise<void> {
        if (this.context.state === 'suspended') {
            await this.context.resume();
        }
    }

    /**
     * Gavel Strike: Heavy thud with reverb
     */
    public playGavelStrike(): void {
        this.resume();
        const t = this.context.currentTime;

        // 1. Implementation of the "Thud" (Impact)
        const osc = this.context.createOscillator();
        const gain = this.context.createGain();

        osc.frequency.setValueAtTime(150, t);
        osc.frequency.exponentialRampToValueAtTime(40, t + 0.1);

        gain.gain.setValueAtTime(1.0, t);
        gain.gain.exponentialRampToValueAtTime(0.01, t + 0.3);

        osc.connect(gain);
        gain.connect(this.masterGain);

        osc.start(t);
        osc.stop(t + 0.3);

        // 2. The "Crack" (Wood hit)
        const osc2 = this.context.createOscillator();
        const gain2 = this.context.createGain();

        osc2.type = 'square';
        osc2.frequency.setValueAtTime(800, t);
        osc2.frequency.exponentialRampToValueAtTime(200, t + 0.05);

        gain2.gain.setValueAtTime(0.3, t);
        gain2.gain.exponentialRampToValueAtTime(0.01, t + 0.05);

        osc2.connect(gain2);
        gain2.connect(this.masterGain);

        osc2.start(t);
        osc2.stop(t + 0.05);

        // 3. Simulated Reverb (Noise tail)
        const reverbTime = 1.5;
        const bufferSize = this.context.sampleRate * reverbTime;
        const buffer = this.context.createBuffer(1, bufferSize, this.context.sampleRate);
        const data = buffer.getChannelData(0);

        for (let i = 0; i < bufferSize; i++) {
            // Decay noise
            data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / bufferSize, 4);
        }

        const noise = this.context.createBufferSource();
        noise.buffer = buffer;
        const noiseGain = this.context.createGain();

        noiseGain.gain.setValueAtTime(0.2, t);
        noiseGain.gain.linearRampToValueAtTime(0, t + reverbTime);

        // Lowpass filter for the reverb
        const filter = this.context.createBiquadFilter();
        filter.type = 'lowpass';
        filter.frequency.value = 400;

        noise.connect(filter);
        filter.connect(noiseGain);
        noiseGain.connect(this.masterGain);

        noise.start(t);
    }

    /**
     * Start Robot Drone (Background Hum)
     */
    public startRobotHum(): void {
        this.resume();
        if (this.robotOscillators.length > 0) return;

        const t = this.context.currentTime;

        // Base low drone
        const osc1 = this.context.createOscillator();
        const gain1 = this.context.createGain();

        osc1.frequency.value = 55; // A1
        osc1.type = 'sine';
        gain1.gain.value = 0.1;

        // Higher harmonic
        const osc2 = this.context.createOscillator();
        const gain2 = this.context.createGain();

        osc2.frequency.value = 110; // A2
        osc2.type = 'sine';
        gain2.gain.value = 0.05;

        // LFO for modulation (Phasing effect)
        const lfo = this.context.createOscillator();
        const lfoGain = this.context.createGain();

        lfo.frequency.value = 0.5; // 0.5 Hz pulse
        lfoGain.gain.value = 10; // Modulate frequency by +/- 10Hz

        lfo.connect(lfoGain);
        lfoGain.connect(osc2.frequency);
        lfo.start(t);

        osc1.connect(gain1);
        osc2.connect(gain2);

        gain1.connect(this.masterGain);
        gain2.connect(this.masterGain);

        osc1.start(t);
        osc2.start(t);

        this.robotOscillators.push(osc1, osc2, lfo);
    }

    /**
     * Cinematic Swoosh (Camera movement)
     */
    public playSwoosh(): void {
        this.resume();
        const t = this.context.currentTime;

        const bufferSize = this.context.sampleRate * 1.5;
        const buffer = this.context.createBuffer(1, bufferSize, this.context.sampleRate);
        const data = buffer.getChannelData(0);

        for (let i = 0; i < bufferSize; i++) {
            data[i] = Math.random() * 2 - 1;
        }

        const noise = this.context.createBufferSource();
        noise.buffer = buffer;

        const filter = this.context.createBiquadFilter();
        filter.type = 'lowpass';
        filter.Q.value = 5;

        // Sweep filter frequency
        filter.frequency.setValueAtTime(200, t);
        filter.frequency.exponentialRampToValueAtTime(2000, t + 0.5);
        filter.frequency.exponentialRampToValueAtTime(100, t + 1.2);

        const gain = this.context.createGain();
        gain.gain.setValueAtTime(0, t);
        gain.gain.linearRampToValueAtTime(0.4, t + 0.5);
        gain.gain.linearRampToValueAtTime(0, t + 1.2);

        noise.connect(filter);
        filter.connect(gain);
        gain.connect(this.masterGain);

        noise.start(t);
    }

    public stopAll(): void {
        this.robotOscillators.forEach(osc => {
            try { osc.stop(); } catch (e) { }
        });
        this.robotOscillators = [];
        this.context.suspend();
    }
}
