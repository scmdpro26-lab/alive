/**
 * SCMD Auto Live - Master Single-Leader Audio Engine & Sound FX Atmosphere (v4.0 Pro)
 * Eliminates Echo, Provides Continuous Background Music with Smart Audio Ducking & Sound FX.
 */

class LiveSpeechEngine {
    constructor() {
        this.audioCtx = null;
        this.currentAudio = null;
        this.isMuted = true;
        this.isUnlocked = false;
        
        // Strict FIFO Queue to ensure only ONE sentence speaks at a time
        this.queue = [];
        this.isProcessingQueue = false;
        this.recentTexts = new Map(); // text -> timestamp
        this.audioCache = new Map();
        this.selectedVoice = 'vi-VN-HoaiMyNeural';

        // Background Live Music Atmosphere
        this.bgMusicEnabled = false;
        this.bgMusicGain = null;
        this.bgMusicOsc1 = null;
        this.bgMusicOsc2 = null;
        this.bgMusicTimer = null;
        this.bgBaseVolume = 0.08; // Normal volume (0..1)
        this.bgDuckVolume = 0.02; // Ducked volume during speech

        // Multi-Tab Single Leader Coordination
        this.tabId = 'tab_' + Math.random().toString(36).substr(2, 9);
        this.isMasterLeader = true;
        this.channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('scmd_live_audio_bus') : null;
        
        this.init();
    }

    init() {
        this.setupGlobalUnlockListener();
        this.setupMultiTabCoordination();
    }

    setupMultiTabCoordination() {
        if (!this.channel) return;

        this.channel.onmessage = (event) => {
            const { type, senderId, text } = event.data || {};
            if (type === 'AUDIO_STARTED' && senderId !== this.tabId) {
                if (this.currentAudio && !this.currentAudio.paused) {
                    this.stopCurrentAudio();
                }
            }
        };
    }

    setupGlobalUnlockListener() {
        const unlock = () => {
            if (!this.isUnlocked) {
                this.unlockAudioContext();
            }
        };
        ['click', 'keydown', 'pointerdown', 'touchstart'].forEach(evt => {
            window.addEventListener(evt, unlock, { passive: true });
        });
    }

    unlockAudioContext() {
        try {
            const AudioContext = window.AudioContext || window.webkitAudioContext;
            if (!this.audioCtx && AudioContext) {
                this.audioCtx = new AudioContext();
            }
            if (this.audioCtx && this.audioCtx.state === 'suspended') {
                this.audioCtx.resume();
            }
            this.isUnlocked = true;
            console.log('[LiveSpeechEngine] AudioContext unlocked.');
            if (this.queue.length > 0 && !this.isMuted) {
                this._processQueue();
            }
        } catch (e) {
            console.warn('[LiveSpeechEngine] AudioContext unlock warning:', e);
        }
    }

    // =========================================================
    // ATMOSPHERE & SOUND FX GENERATOR (NO EXTERNAL ASSETS NEEDED)
    // =========================================================

    playTingTing() {
        /** Dual crystal chime for Cart Open / Pin Product */
        try {
            this.unlockAudioContext();
            if (!this.audioCtx) return;
            const now = this.audioCtx.currentTime;

            // Note 1: E6 (1318 Hz)
            const osc1 = this.audioCtx.createOscillator();
            const gain1 = this.audioCtx.createGain();
            osc1.type = 'sine';
            osc1.frequency.setValueAtTime(1318, now);
            gain1.gain.setValueAtTime(0.18, now);
            gain1.gain.exponentialRampToValueAtTime(0.0001, now + 0.35);
            osc1.connect(gain1);
            gain1.connect(this.audioCtx.destination);
            osc1.start(now);
            osc1.stop(now + 0.35);

            // Note 2: B6 (1975 Hz) after 90ms
            const osc2 = this.audioCtx.createOscillator();
            const gain2 = this.audioCtx.createGain();
            osc2.type = 'sine';
            osc2.frequency.setValueAtTime(1975, now + 0.09);
            gain2.gain.setValueAtTime(0.22, now + 0.09);
            gain2.gain.exponentialRampToValueAtTime(0.0001, now + 0.55);
            osc2.connect(gain2);
            gain2.connect(this.audioCtx.destination);
            osc2.start(now + 0.09);
            osc2.stop(now + 0.55);
        } catch (e) {}
    }

    playOrderCelebration() {
        /** Festive 3-note celebration chime for Paid Order */
        try {
            this.unlockAudioContext();
            if (!this.audioCtx) return;
            const now = this.audioCtx.currentTime;
            const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6
            notes.forEach((freq, i) => {
                const osc = this.audioCtx.createOscillator();
                const gain = this.audioCtx.createGain();
                osc.type = 'triangle';
                osc.frequency.setValueAtTime(freq, now + i * 0.08);
                gain.gain.setValueAtTime(0.2, now + i * 0.08);
                gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.08 + 0.6);
                osc.connect(gain);
                gain.connect(this.audioCtx.destination);
                osc.start(now + i * 0.08);
                osc.stop(now + i * 0.08 + 0.6);
            });
        } catch (e) {}
    }

    playDealAlert() {
        /** Urgent pulse for Flash Sale */
        try {
            this.unlockAudioContext();
            if (!this.audioCtx) return;
            const now = this.audioCtx.currentTime;
            for (let i = 0; i < 3; i++) {
                const osc = this.audioCtx.createOscillator();
                const gain = this.audioCtx.createGain();
                osc.type = 'sawtooth';
                osc.frequency.setValueAtTime(440, now + i * 0.12);
                osc.frequency.exponentialRampToValueAtTime(880, now + i * 0.12 + 0.1);
                gain.gain.setValueAtTime(0.12, now + i * 0.12);
                gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.12 + 0.11);
                osc.connect(gain);
                gain.connect(this.audioCtx.destination);
                osc.start(now + i * 0.12);
                osc.stop(now + i * 0.12 + 0.11);
            }
        } catch (e) {}
    }

    // =========================================================
    // BACKGROUND LIVE MUSIC ENGINE WITH SMART AUDIO DUCKING
    // =========================================================

    toggleBackgroundMusic() {
        this.bgMusicEnabled = !this.bgMusicEnabled;
        if (this.bgMusicEnabled) {
            this._startLiveAtmosphereBeat();
        } else {
            this._stopLiveAtmosphereBeat();
        }
        return this.bgMusicEnabled;
    }

    _startLiveAtmosphereBeat() {
        try {
            this.unlockAudioContext();
            if (!this.audioCtx) return;
            if (this.bgMusicGain) return;

            this.bgMusicGain = this.audioCtx.createGain();
            this.bgMusicGain.gain.setValueAtTime(this.bgBaseVolume, this.audioCtx.currentTime);
            this.bgMusicGain.connect(this.audioCtx.destination);

            // Create gentle rhythmic pulse loop
            const beatStep = () => {
                if (!this.bgMusicEnabled || !this.audioCtx) return;
                const t = this.audioCtx.currentTime;
                
                // Soft warm chord pad (A3 / E4)
                const osc = this.audioCtx.createOscillator();
                const noteGain = this.audioCtx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(220, t); // A3
                noteGain.gain.setValueAtTime(0.08, t);
                noteGain.gain.exponentialRampToValueAtTime(0.001, t + 0.8);
                osc.connect(noteGain);
                noteGain.connect(this.bgMusicGain);
                osc.start(t);
                osc.stop(t + 0.8);

                this.bgMusicTimer = setTimeout(beatStep, 1000);
            };
            beatStep();
            console.log('[LiveSpeechEngine] Background Live Atmosphere Music started.');
        } catch (e) {
            console.warn('[LiveSpeechEngine] Background music error:', e);
        }
    }

    _stopLiveAtmosphereBeat() {
        if (this.bgMusicTimer) {
            clearTimeout(this.bgMusicTimer);
            this.bgMusicTimer = null;
        }
        if (this.bgMusicGain) {
            try { this.bgMusicGain.disconnect(); } catch (e) {}
            this.bgMusicGain = null;
        }
        console.log('[LiveSpeechEngine] Background Live Atmosphere Music stopped.');
    }

    _duckMusic() {
        if (this.bgMusicGain && this.audioCtx) {
            this.bgMusicGain.gain.setTargetAtTime(this.bgDuckVolume, this.audioCtx.currentTime, 0.1);
        }
    }

    _unduckMusic() {
        if (this.bgMusicGain && this.audioCtx) {
            this.bgMusicGain.gain.setTargetAtTime(this.bgBaseVolume, this.audioCtx.currentTime, 0.4);
        }
    }

    // =========================================================
    // SEQUENTIAL FIFO SPEECH QUEUE WITH DUCKING INTEGRATION
    // =========================================================

    speak(text, options = {}) {
        if (!text) return;
        const clean = text.replace(/["*#]/g, '').trim();
        if (!clean) return;

        const now = Date.now();
        if (!options.interrupt && this.recentTexts.has(clean)) {
            const lastTime = this.recentTexts.get(clean);
            if (now - lastTime < 6000) return;
        }
        this.recentTexts.set(clean, now);

        if (this.recentTexts.size > 50) {
            for (const [k, t] of this.recentTexts.entries()) {
                if (now - t > 15000) this.recentTexts.delete(k);
            }
        }

        if (options.interrupt) {
            this.queue = [];
            this.stopCurrentAudio();
        }

        this.queue.push({ text: clean, options });

        if (!this.isMuted) {
            this._processQueue();
        }
    }

    async _processQueue() {
        if (this.isProcessingQueue || this.queue.length === 0 || this.isMuted) {
            return;
        }

        this.isProcessingQueue = true;
        const task = this.queue.shift();

        try {
            this._duckMusic();
            await this._executeAudioTask(task.text, task.options);
        } catch (err) {
            console.warn('[LiveSpeechEngine] Task execution error:', err);
        } finally {
            this.isProcessingQueue = false;
            this._unduckMusic();
            if (this.queue.length > 0 && !this.isMuted) {
                setTimeout(() => this._processQueue(), 250);
            }
        }
    }

    _executeAudioTask(cleanText, options = {}) {
        return new Promise(async (resolve) => {
            try {
                let blobUrl = this.audioCache.get(cleanText);
                if (!blobUrl) {
                    const res = await fetch('/api/tts/synthesize', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            text: cleanText,
                            voice: options.voice || this.selectedVoice
                        })
                    });

                    if (res.ok) {
                        const blob = await res.blob();
                        blobUrl = URL.createObjectURL(blob);
                        if (this.audioCache.size < 100) {
                            this.audioCache.set(cleanText, blobUrl);
                        }
                    } else {
                        throw new Error(`TTS API returned ${res.status}`);
                    }
                }

                if (!blobUrl) {
                    resolve();
                    return;
                }

                if (this.channel) {
                    this.channel.postMessage({
                        type: 'AUDIO_STARTED',
                        senderId: this.tabId,
                        text: cleanText
                    });
                }

                const audio = new Audio(blobUrl);
                audio.volume = 1.0;
                this.currentAudio = audio;
                window.isMCSpeaking = true;

                let isDone = false;
                const finish = () => {
                    if (isDone) return;
                    isDone = true;
                    this.currentAudio = null;
                    window.isMCSpeaking = false;
                    resolve();
                };

                audio.onended = finish;
                audio.onerror = (e) => {
                    console.warn('[LiveSpeechEngine] Audio playback error:', e);
                    finish();
                };

                const safetyTimeout = setTimeout(finish, 15000);

                const playPromise = audio.play();
                if (playPromise !== undefined) {
                    playPromise.catch((err) => {
                        console.warn('[LiveSpeechEngine] Play rejected (browser user gesture requirement):', err);
                        clearTimeout(safetyTimeout);
                        finish();
                    });
                }
            } catch (err) {
                console.warn('[LiveSpeechEngine] Fetch failed, fallback:', err);
                resolve();
            }
        });
    }

    stopCurrentAudio() {
        if (this.currentAudio) {
            try {
                this.currentAudio.pause();
                this.currentAudio.currentTime = 0;
            } catch (e) {}
            this.currentAudio = null;
        }
        window.isMCSpeaking = false;
        this._unduckMusic();
    }

    unmute() {
        this.isMuted = false;
        this.unlockAudioContext();
        this.playTingTing();
        if (this.queue.length > 0) {
            this._processQueue();
        }
        return true;
    }

    mute() {
        this.isMuted = true;
        this.queue = [];
        this.stopCurrentAudio();
        return false;
    }

    toggle() {
        if (this.isMuted) {
            this.unmute();
            this.speak("Dạ em chào quý anh chị, âm thanh livestream tự động đã sẵn sàng rồi ạ!", { interrupt: true });
            return true;
        } else {
            this.mute();
            return false;
        }
    }
}

if (typeof window !== 'undefined') {
    window.LiveSpeechEngine = new LiveSpeechEngine();
}
