/**
 * SCMD Auto Live - Master Single-Leader Audio Engine & Sound FX Atmosphere (v5.0 Pro)
 * 
 * Invariants & Architecture:
 * 1. Single-Leader Arbiter:
 *    - Automatically mutes speech and video audio when running inside <iframe> (e.g. index.html Monitor preview).
 *    - Multi-Tab BroadcastChannel bus ensures only ONE master stream emits audio across browser tabs.
 * 2. Audio Preemption & Intelligent Ducking:
 *    - Baseline background video volume is kept at pleasant ambient level (20%).
 *    - When MC speaks (AI TTS or WebSpeech) -> immediately ducks all background videos and BGM to 5%.
 *    - When MC finishes speaking -> smoothly restores video and BGM volume.
 * 3. Strict Sequential FIFO Speech Mutex:
 *    - Prevents overlapping voices.
 *    - Supports instant emergency preemption (interrupt: true).
 */

class LiveSpeechEngine {
    static getInstance() {
        if (typeof window !== 'undefined') {
            if (!window.__scmdSpeechInstance) {
                window.__scmdSpeechInstance = new LiveSpeechEngine();
            }
            return window.__scmdSpeechInstance;
        }
        return new LiveSpeechEngine();
    }

    static unlockAudioContext() { return this.getInstance().unlockAudioContext(); }
    static playTingTing() { return this.getInstance().playTingTing(); }
    static playDealAlert() { return this.getInstance().playDealAlert(); }
    static playOrderCelebration() { return this.getInstance().playOrderCelebration(); }
    static toggleBackgroundMusic() { return this.getInstance().toggleBackgroundMusic(); }
    static toggle() { return this.getInstance().toggle(); }
    static unmute() { return this.getInstance().unmute(); }
    static mute() { return this.getInstance().mute(); }
    static emergencyStop() { return this.getInstance().emergencyStop(); }
    static setVoice(voiceId) { return this.getInstance().setVoice(voiceId); }
    static speak(text, options) { return this.getInstance().speak(text, options); }
    static stopCurrentAudio() { return this.getInstance().stopCurrentAudio(); }
    static duckAllMedia() { return this.getInstance()._duckAllMedia(); }
    static unduckAllMedia() { return this.getInstance()._unduckAllMedia(); }

    constructor() {
        this.audioCtx = null;
        this.currentAudio = null;
        this.isUnlocked = false;
        this.hasUserGesture = false;
        
        // Detect iframe / preview container
        this.isInsideIframe = (typeof window !== 'undefined') && (
            (window.self !== window.top) || 
            (new URLSearchParams(window.location.search).get('preview') === '1') ||
            (new URLSearchParams(window.location.search).get('iframe') === '1')
        );
        
        // Mute by default if inside iframe to prevent double echo
        this.isMuted = this.isInsideIframe;

        // Strict FIFO Queue to ensure only ONE sentence speaks at a time
        this.queue = [];
        this.isProcessingQueue = false;
        this.recentTexts = new Map(); // text -> timestamp
        this.audioCache = new Map();
        this.selectedVoice = 'vi-VN-HoaiMyNeural';

        // Background Live Music Atmosphere & Video Ducking
        this.bgMusicEnabled = false;
        this.bgMusicGain = null;
        this.bgMusicTimer = null;
        this.bgBaseVolume = 0.22; // Clear, pleasant background volume (0..1)
        this.bgDuckVolume = 0.05; // Ducked volume during speech (5%)
        this.videoBaseVolume = 0.20; // Default background video volume (20%)
        this.videoDuckVolume = 0.05; // Ducked video volume (5%)

        // Multi-Tab Single Leader Coordination
        this.tabId = 'tab_' + Math.random().toString(36).substr(2, 9);
        this.isMasterLeader = !this.isInsideIframe;
        this.channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('scmd_live_audio_bus') : null;
        
        this.init();
    }

    init() {
        this.setupGlobalUnlockListener();
        this.setupMultiTabCoordination();
        this.enforceIframeMutePolicy();
    }

    enforceIframeMutePolicy() {
        if (typeof window === 'undefined') return;

        if (this.isInsideIframe) {
            this.isMuted = true;
            // Mute all video elements immediately
            const muteVideos = () => {
                document.querySelectorAll('video').forEach(v => {
                    v.muted = true;
                    v.volume = 0.0;
                });
            };
            muteVideos();
            window.addEventListener('DOMContentLoaded', muteVideos);
            setInterval(muteVideos, 2000);
        }
    }

    setupMultiTabCoordination() {
        if (!this.channel) return;

        this.channel.onmessage = (event) => {
            const { type, senderId, isIframe } = event.data || {};
            if (type === 'AUDIO_STARTED' && senderId !== this.tabId) {
                // If another master standalone tab is speaking, subordinate or secondary tab yields
                if (this.isInsideIframe || !this.isMasterLeader) {
                    this.stopCurrentAudio();
                }
            }
        };
    }

    setupGlobalUnlockListener() {
        const unlock = () => {
            this.hasUserGesture = true;
            if (!this.isUnlocked) {
                this.unlockAudioContext();
            }
        };
        if (typeof window !== 'undefined') {
            ['click', 'pointerdown', 'keydown', 'touchstart'].forEach(evt => {
                window.addEventListener(evt, unlock, { passive: true });
            });
        }
    }

    async _getAudioContext() {
        try {
            const AudioContext = window.AudioContext || window.webkitAudioContext;
            if (!this.audioCtx && AudioContext) {
                this.audioCtx = new AudioContext();
            }
            if (this.hasUserGesture && this.audioCtx && this.audioCtx.state === 'suspended') {
                await this.audioCtx.resume();
            }
            this.isUnlocked = true;
            return this.audioCtx;
        } catch (e) {
            console.warn('[LiveSpeechEngine] AudioContext init error:', e);
            return null;
        }
    }

    unlockAudioContext() {
        this._getAudioContext();
    }

    // =========================================================
    // ATMOSPHERE & SOUND FX GENERATOR (NO EXTERNAL ASSETS NEEDED)
    // =========================================================

    async playTingTing() {
        if (this.isMuted || this.isInsideIframe) return;
        try {
            const ctx = await this._getAudioContext();
            if (!ctx) return;
            const now = ctx.currentTime;

            // Note 1: E6 (1318 Hz)
            const osc1 = ctx.createOscillator();
            const gain1 = ctx.createGain();
            osc1.type = 'sine';
            osc1.frequency.setValueAtTime(1318, now);
            gain1.gain.setValueAtTime(0.3, now);
            gain1.gain.exponentialRampToValueAtTime(0.0001, now + 0.35);
            osc1.connect(gain1);
            gain1.connect(ctx.destination);
            osc1.start(now);
            osc1.stop(now + 0.35);

            // Note 2: B6 (1975 Hz) after 90ms
            const osc2 = ctx.createOscillator();
            const gain2 = ctx.createGain();
            osc2.type = 'sine';
            osc2.frequency.setValueAtTime(1975, now + 0.09);
            gain2.gain.setValueAtTime(0.35, now + 0.09);
            gain2.gain.exponentialRampToValueAtTime(0.0001, now + 0.55);
            osc2.connect(gain2);
            gain2.connect(ctx.destination);
            osc2.start(now + 0.09);
            osc2.stop(now + 0.55);
        } catch (e) {
            console.warn('[LiveSpeechEngine] playTingTing error:', e);
        }
    }

    async playDealAlert() {
        if (this.isMuted || this.isInsideIframe) return;
        try {
            const ctx = await this._getAudioContext();
            if (!ctx) return;
            const now = ctx.currentTime;

            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'triangle';

            osc.frequency.setValueAtTime(587.33, now); // D5
            osc.frequency.setValueAtTime(880.00, now + 0.12); // A5
            osc.frequency.setValueAtTime(1174.66, now + 0.24); // D6

            gain.gain.setValueAtTime(0.35, now);
            gain.gain.linearRampToValueAtTime(0.4, now + 0.24);
            gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.6);

            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now);
            osc.stop(now + 0.6);
        } catch (e) {
            console.warn('[LiveSpeechEngine] playDealAlert error:', e);
        }
    }

    async playOrderCelebration() {
        if (this.isMuted || this.isInsideIframe) return;
        try {
            const ctx = await this._getAudioContext();
            if (!ctx) return;
            const now = ctx.currentTime;
            const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6

            notes.forEach((freq, idx) => {
                const noteTime = now + (idx * 0.09);
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, noteTime);

                gain.gain.setValueAtTime(0.32, noteTime);
                gain.gain.exponentialRampToValueAtTime(0.0001, noteTime + 0.45);

                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(noteTime);
                osc.stop(noteTime + 0.45);
            });
        } catch (e) {
            console.warn('[LiveSpeechEngine] playOrderCelebration error:', e);
        }
    }

    // =========================================================
    // BACKGROUND LIVE MUSIC ATMOSPHERE WITH AUTO-DUCKING
    // =========================================================

    setVoice(voiceId) {
        if (voiceId && typeof voiceId === 'string') {
            this.selectedVoice = voiceId.trim();
        }
        return this.selectedVoice;
    }

    toggleBackgroundMusic() {
        if (this.bgMusicEnabled) {
            this.bgMusicEnabled = false;
            this._stopLiveAtmosphereBeat();
            return false;
        } else {
            this.bgMusicEnabled = true;
            this.isMuted = false;
            this.unlockAudioContext();
            this._startLiveAtmosphereBeat();
            return true;
        }
    }

    async _startLiveAtmosphereBeat() {
        if (this.isInsideIframe) return;
        this.isMuted = false;
        try {
            const ctx = await this._getAudioContext();
            if (!ctx) return;
            if (ctx.state === 'suspended') {
                await ctx.resume().catch(() => {});
            }

            this._stopLiveAtmosphereBeat();

            this.bgMusicGain = ctx.createGain();
            this.bgMusicGain.gain.setValueAtTime(this.bgBaseVolume, ctx.currentTime);
            this.bgMusicGain.connect(ctx.destination);

            const chords = [
                [261.63, 329.63, 392.00], // C
                [349.23, 440.00, 523.25], // F
                [392.00, 493.88, 587.33], // G
                [220.00, 261.63, 329.63]  // Am
            ];
            let chordIdx = 0;

            const beatStep = () => {
                if (!this.bgMusicEnabled || !this.bgMusicGain || !this.audioCtx) return;
                const t = this.audioCtx.currentTime;
                const currentChord = chords[chordIdx];
                chordIdx = (chordIdx + 1) % chords.length;

                currentChord.forEach(freq => {
                    const osc = this.audioCtx.createOscillator();
                    const oscGain = this.audioCtx.createGain();
                    osc.type = 'sine';
                    osc.frequency.setValueAtTime(freq, t);

                    oscGain.gain.setValueAtTime(0.0001, t);
                    oscGain.gain.linearRampToValueAtTime(0.08, t + 0.15);
                    oscGain.gain.exponentialRampToValueAtTime(0.0001, t + 1.75);

                    osc.connect(oscGain);
                    oscGain.connect(this.bgMusicGain);
                    osc.start(t);
                    osc.stop(t + 1.8);
                });

                this.bgMusicTimer = setTimeout(beatStep, 1800);
            };
            beatStep();
        } catch (e) {
            console.warn('[LiveSpeechEngine] Background music error:', e);
        }
    }

    _stopLiveAtmosphereBeat() {
        if (this.bgMusicTimer) {
            clearTimeout(this.bgMusicTimer);
            this.bgMusicTimer = null;
        }
        if (this.bgMusicGain && this.audioCtx) {
            try {
                this.bgMusicGain.disconnect();
            } catch(e) {}
            this.bgMusicGain = null;
        }
    }

    // =========================================================
    // 🎛️ UNIVERSAL AUDIO PREEMPTION & DUCKING ENGINE
    // =========================================================

    _duckAllMedia() {
        // 1. Duck synthesized BGM
        if (this.bgMusicGain && this.audioCtx) {
            this.bgMusicGain.gain.setTargetAtTime(this.bgDuckVolume, this.audioCtx.currentTime, 0.08);
        }

        // 2. Duck all live background videos to 5%
        if (typeof document !== 'undefined' && !this.isInsideIframe) {
            document.querySelectorAll('video').forEach(v => {
                try {
                    v.volume = this.videoDuckVolume;
                } catch(e) {}
            });
        }
    }

    _unduckAllMedia() {
        // 1. Restore synthesized BGM
        if (this.bgMusicGain && this.audioCtx) {
            this.bgMusicGain.gain.setTargetAtTime(this.bgBaseVolume, this.audioCtx.currentTime, 0.35);
        }

        // 2. Restore all live background videos to baseline 20%
        if (typeof document !== 'undefined' && !this.isInsideIframe) {
            document.querySelectorAll('video').forEach(v => {
                try {
                    if (!v.muted) {
                        v.volume = this.videoBaseVolume;
                    }
                } catch(e) {}
            });
        }
    }

    // =========================================================
    // SEQUENTIAL FIFO SPEECH QUEUE WITH PREEMPTION & DUCKING
    // =========================================================

    speak(text, options = {}) {
        if (!text || this.isMuted || this.isInsideIframe) return;
        const clean = text.replace(/["*#]/g, '').trim();
        if (!clean) return;

        const now = Date.now();
        if (!options.interrupt && this.recentTexts.has(clean)) {
            const lastTime = this.recentTexts.get(clean);
            if (now - lastTime < 5000) return;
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

        if (!this.isProcessingQueue) {
            this._processQueue();
        }
    }

    async _processQueue() {
        if (this.isProcessingQueue || this.queue.length === 0 || this.isMuted || this.isInsideIframe) {
            return;
        }

        this.isProcessingQueue = true;
        const task = this.queue.shift();

        try {
            this._duckAllMedia();
            await this._executeAudioTask(task.text, task.options);
        } catch (err) {
            console.warn('[LiveSpeechEngine] Task execution error:', err);
        } finally {
            this.isProcessingQueue = false;
            this._unduckAllMedia();
            if (this.queue.length > 0 && !this.isMuted && !this.isInsideIframe) {
                setTimeout(() => this._processQueue(), 200);
            }
        }
    }

    _executeAudioTask(cleanText, options = {}) {
        return new Promise(async (resolve) => {
            let isDone = false;
            const finish = () => {
                if (isDone) return;
                isDone = true;
                this.currentAudio = null;
                window.isMCSpeaking = false;
                window.isMCMouthSpeaking = false;
                resolve();
            };

            try {
                const voiceToUse = options.voice || this.selectedVoice || 'vi-VN-HoaiMyNeural';
                const cacheKey = `${voiceToUse}:${cleanText}`;
                let blobUrl = this.audioCache.get(cacheKey);

                if (!blobUrl) {
                    const headers = { 'Content-Type': 'application/json' };
                    const token = (typeof window !== 'undefined') ? (window.__SCMD_AUTH_TOKEN__ || (new URLSearchParams(window.location.search)).get('token')) : null;
                    if (token) {
                        headers['X-SCMD-Token'] = token;
                    }
                    const res = await fetch('/api/tts/synthesize', {
                        method: 'POST',
                        headers: headers,
                        body: JSON.stringify({
                            text: cleanText,
                            voice: voiceToUse,
                            voice_id: voiceToUse
                        })
                    });

                    if (res.ok) {
                        const blob = await res.blob();
                        blobUrl = URL.createObjectURL(blob);
                        if (this.audioCache.size < 150) {
                            this.audioCache.set(cacheKey, blobUrl);
                        }
                    }
                }

                if (blobUrl) {
                    if (this.channel) {
                        this.channel.postMessage({
                            type: 'AUDIO_STARTED',
                            senderId: this.tabId,
                            isIframe: this.isInsideIframe,
                            text: cleanText
                        });
                    }

                    let audio = document.getElementById('scmd-live-speaker');
                    if (!audio) {
                        audio = document.createElement('audio');
                        audio.id = 'scmd-live-speaker';
                        audio.autoplay = true;
                        audio.playsInline = true;
                        audio.style.display = 'none';
                        document.body.appendChild(audio);
                    }

                    audio.src = blobUrl;
                    audio.volume = 1.0;
                    audio.muted = false;
                    this.currentAudio = audio;
                    window.isMCSpeaking = true;
                    window.isMCMouthSpeaking = true;

                    audio.onended = finish;
                    audio.onerror = (e) => {
                        console.warn('[LiveSpeechEngine] Audio playback error:', e);
                        finish();
                    };

                    const safetyTimeout = setTimeout(finish, 15000);
                    const p = audio.play();
                    if (p !== undefined) {
                        p.catch((err) => {
                            if (err && err.name === 'NotAllowedError') {
                                console.warn('[LiveSpeechEngine] Autoplay NotAllowedError handled gracefully:', err);
                            } else {
                                console.warn('[LiveSpeechEngine] Audio play promise catch:', err);
                            }
                            clearTimeout(safetyTimeout);
                            this._fallbackWebSpeech(cleanText, finish);
                        });
                    }
                    return;
                }
            } catch (err) {
                console.warn('[LiveSpeechEngine] Fetch failed, fallback to WebSpeech:', err);
            }

            // Fallback to Web Speech Synthesis if TTS server unreachable
            this._fallbackWebSpeech(cleanText, finish);
        });
    }

    _fallbackWebSpeech(text, callback) {
        if (typeof window !== 'undefined' && window.speechSynthesis) {
            try {
                window.speechSynthesis.cancel();
                const utter = new SpeechSynthesisUtterance(text);
                utter.lang = 'vi-VN';
                utter.rate = 1.05;
                window.isMCSpeaking = true;
                window.isMCMouthSpeaking = true;
                utter.onend = () => {
                    window.isMCSpeaking = false;
                    window.isMCMouthSpeaking = false;
                    if (callback) callback();
                };
                utter.onerror = () => {
                    window.isMCSpeaking = false;
                    window.isMCMouthSpeaking = false;
                    if (callback) callback();
                };
                window.speechSynthesis.speak(utter);
                return;
            } catch(e) {}
        }
        if (callback) callback();
    }

    stopCurrentAudio() {
        if (this.currentAudio) {
            try {
                this.currentAudio.pause();
                this.currentAudio.currentTime = 0;
            } catch (e) {}
            this.currentAudio = null;
        }
        if (typeof window !== 'undefined' && window.speechSynthesis) {
            try { window.speechSynthesis.cancel(); } catch(e) {}
        }
        window.isMCSpeaking = false;
        window.isMCMouthSpeaking = false;
        this._unduckAllMedia();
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

    emergencyStop() {
        this.isMuted = true;
        this.queue = [];
        this.stopCurrentAudio();
        this._stopLiveAtmosphereBeat();
        if (typeof document !== 'undefined') {
            document.querySelectorAll('audio, video').forEach(el => {
                try {
                    el.pause();
                    el.currentTime = 0;
                } catch(e) {}
            });
        }
        return false;
    }

    setVoice(voiceId) {
        if (voiceId && typeof voiceId === 'string') {
            this.selectedVoice = voiceId.trim();
        }
        return this.selectedVoice;
    }

    toggle() {
        this.isMuted = false;
        this.unlockAudioContext();
        this.playTingTing();
        this.speak("Dạ em chào quý anh chị, âm thanh livestream tự động đã sẵn sàng rồi ạ!", { interrupt: true });
        return true;
    }
}

if (typeof window !== 'undefined') {
    window.LiveSpeechEngine = LiveSpeechEngine;
    window.liveSpeechEngine = LiveSpeechEngine.getInstance();
}
