/**
 * SCMD Super-Cute 3D Cyber Mascot Performer (v8.0 Organic Floating Bubble Engine)
 * 
 * Key Highlights:
 * 1. Organic 2D Drift & Double Harmonic Waves:
 *    - Physics-based continuous harmonic float (never static > 1s, anti-TikTok static scanning).
 *    - Spring inertia & dynamic flight tilt (body leans +-8 deg into velocity).
 * 2. Kawaii Expressive LED OLED Face:
 *    - Big sparkling cyan eyes with pupil roaming & randomized natural blinks.
 *    - 5-bar animated cyan Equalizer voice visualizer (realtime speech sync).
 *    - Morphing emotion shapes (Normal glossy, Happy `^_^`, 4-point Star Eyes, Winking, Focused).
 * 3. Cute Micro-Animations & Gestures:
 *    - Greeting waving hand, pointing at price deal, celebratory double-hand cheers.
 *    - 360-degree 3D Somersault Spin with perspective scaling on orders/celebrations.
 * 4. Dual Thruster Bubble Particle Trail:
 *    - Iridescent floating micro-bubbles & cyan stardust drifting from thruster pods.
 */

class VirtualMCRenderer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.width = canvas.width;
        this.height = canvas.height;

        // State & Emotion
        this.isSpeaking = false;
        this.currentGesture = 'IDLE'; // IDLE, GREETING, POINT_PRODUCT, RAISE_SIGN, CELEBRATE, TALKING
        this.expression = 'NORMAL';    // NORMAL, HAPPY, TALKING, LISTENING, CELEBRATE, WINK, BLUSHING
        this.activeBadgeText = '✓';
        this.activeBadgeType = 'CHECK'; // CHECK, SALE, CART

        // Physics & Anti-Detection Drift Engine
        this.frame = 0;
        this.driftX = 0;
        this.driftY = 0;
        this.driftTilt = 0;
        this.driftScale = 1.0;
        this.velX = 0;
        this.velY = 0;
        this.prevX = 0;
        this.prevY = 0;

        // Target spring offsets (for reacting to comments / pointing deals)
        this.targetOffsetX = 0;
        this.targetOffsetY = 0;
        this.currentOffsetX = 0;
        this.currentOffsetY = 0;

        // Dynamic Random Waypoint Roam Engine
        this.isAutoRoam = true;
        this.roamTargetX = 0;
        this.roamTargetY = 0;
        this.lastRoamChange = Date.now();
        this.nextRoamInterval = 3500;
        this.lastAutoSpinTime = Date.now();
        this.nextAutoSpinInterval = 14000;

        // 3D Somersault 360 Spin & Victory Spiral Lift-off Engine
        this.isSpinning = false;
        this.spinProgress = 0;
        this.spinSpeed = 0.04;

        this.isVictorySpiral = false;
        this.spiralProgress = 0.0;
        this.spiralOffsetX = 0;
        this.spiralOffsetY = 0;
        this.victoryHaloRot = 0.0;
        this.spiralBuyerName = 'Khách Hàng';

        // Facial Micro-Animations
        this.blinkProgress = 0;
        this.lastBlinkTime = Date.now();
        this.nextBlinkInterval = 3000 + Math.random() * 1200;
        this.eyePupilX = 0;
        this.eyePupilY = 0;
        this.pupilTargetX = 0;
        this.pupilTargetY = 0;
        this.lastPupilLookTime = Date.now();

        this.mouthLevel = 0;
        this.equalizerBars = [0.2, 0.5, 0.8, 0.5, 0.2];
        this.headTilt = 0;
        this.headTargetTilt = 0;
        this.earWobble = 0;
        this.hoverOffset = 0;
        this.armWave = 0;
        this.blushGlow = 0.5;

        // Particle System (Bubbles & Confetti)
        this.bubbleParticles = [];
        this.celebrateParticles = [];

        // High-Gloss 3D Claymorphism & Neon Palette
        this.p = {
            botWhiteHigh: '#FFFFFF',
            botWhiteMid: '#F8FAFC',
            botWhiteBase: '#E2E8F0',
            botShadow: '#94A3B8',
            botDarkMetal: '#1E293B',
            visorBlack: '#080C14',
            visorGlass: 'rgba(255, 255, 255, 0.35)',
            cyanGlow: '#38BDF8',
            cyanCore: '#00F0FF',
            cyanEye: '#38BDF8',
            pinkBlush: 'rgba(244, 114, 182, 0.65)',
            pinkBlushBright: 'rgba(251, 113, 133, 0.95)',
            scmdNavy: '#0F172A',
            scmdShieldBg: '#0A0F1D',
            scmdShieldCyan: '#00F0FF',
            scmdShieldGlow: 'rgba(0, 240, 255, 0.65)',
            thrusterCore: '#38BDF8',
            thrusterGlow: 'rgba(0, 240, 255, 0.65)',
            bubbleBorder: 'rgba(56, 189, 248, 0.75)',
            bubbleInside: 'rgba(0, 240, 255, 0.15)',
            goldStar: '#FBBF24'
        };
    }

    start() {
        const loop = () => {
            this.update();
            this.draw();
            requestAnimationFrame(loop);
        };
        requestAnimationFrame(loop);
    }

    updateState(telemetry) {
        if (!telemetry) return;

        const speaking = telemetry.assistant_state === 'SPEAKING' || 
                         !!telemetry.current_audio_action_id || 
                         (typeof window !== 'undefined' && !!window.isMCMouthSpeaking);
        this.isSpeaking = speaking;

        const mcAction = telemetry.current_mc_action_id || telemetry.mc_state || '';
        const isFlash = telemetry.discount_percent > 0 || (telemetry.pinned_product && telemetry.pinned_product.is_flash_sale);

        if (mcAction.includes('CELEBRATE') || telemetry.current_mc_action_type === 'CELEBRATE') {
            this.triggerCelebration();
        } else if (isFlash) {
            this.currentGesture = 'POINT_PRODUCT';
            this.expression = 'HAPPY';
            this.activeBadgeText = `-${telemetry.discount_percent || 35}%`;
            this.activeBadgeType = 'SALE';
            this.targetOffsetX = -25;
            this.targetOffsetY = -15;
        } else if (telemetry.pinned_product || mcAction.includes('POINT') || mcAction.includes('PRESENT')) {
            this.currentGesture = 'POINT_PRODUCT';
            this.expression = speaking ? 'TALKING' : 'HAPPY';
            this.activeBadgeText = '✓';
            this.activeBadgeType = 'CHECK';
            this.targetOffsetX = -30;
            this.targetOffsetY = -10;
        } else if (speaking) {
            this.currentGesture = 'TALKING';
            this.expression = 'TALKING';
            this.targetOffsetX = -15;
            this.targetOffsetY = 10;
        } else {
            this.currentGesture = 'IDLE';
            this.expression = 'NORMAL';
            this.targetOffsetX = 0;
            this.targetOffsetY = 0;
        }

        // Cute curious head tilt when explaining or answering comments
        if (speaking) {
            this.headTargetTilt = Math.sin(this.frame * 0.045) * 0.12;
        } else {
            this.headTargetTilt = 0;
        }
    }

    triggerCelebration(buyerName = 'Quý Khách') {
        this.triggerVictoryCelebration(buyerName);
    }

    triggerVictoryCelebration(buyerName = 'Quý Khách') {
        this.spiralBuyerName = buyerName;
        this.isVictorySpiral = true;
        this.spiralProgress = 0.0;
        this.currentGesture = 'CELEBRATE';
        this.expression = 'CELEBRATE';

        const centerX = this.width / 2;
        const centerY = this.height * 0.48;

        for (let i = 0; i < 55; i++) {
            this.celebrateParticles.push({
                x: centerX + (Math.random() - 0.5) * 180,
                y: centerY + (Math.random() - 0.5) * 140,
                vx: (Math.random() - 0.5) * 10,
                vy: -Math.random() * 10 - 4,
                size: Math.random() * 9 + 4,
                color: ['#FBBF24', '#F59E0B', '#00F0FF', '#38BDF8', '#F43F5E', '#EC4899', '#10B981'][Math.floor(Math.random() * 7)],
                alpha: 1.0,
                vRot: (Math.random() - 0.5) * 0.25,
                rot: Math.random() * Math.PI * 2,
                shape: Math.random() > 0.35 ? 'STAR' : 'BUBBLE'
            });
        }
    }

    triggerSpin() {
        this.isSpinning = true;
        this.spinProgress = 0;
        if (this.expression !== 'CELEBRATE') {
            this.expression = 'HAPPY';
        }

        const centerX = this.width / 2;
        const centerY = this.height * 0.48;

        for (let i = 0; i < 35; i++) {
            this.celebrateParticles.push({
                x: centerX + (Math.random() - 0.5) * 160,
                y: centerY + (Math.random() - 0.5) * 120,
                vx: (Math.random() - 0.5) * 8,
                vy: -Math.random() * 8 - 3,
                size: Math.random() * 8 + 4,
                color: ['#00F0FF', '#38BDF8', '#F43F5E', '#FBBF24', '#A855F7', '#10B981'][Math.floor(Math.random() * 6)],
                alpha: 1.0,
                vRot: (Math.random() - 0.5) * 0.22,
                rot: Math.random() * Math.PI * 2,
                shape: Math.random() > 0.4 ? 'STAR' : 'BUBBLE'
            });
        }
    }

    setRoamMode(enabled) {
        this.isAutoRoam = !!enabled;
        if (!this.isAutoRoam) {
            this.roamTargetX = 0;
            this.roamTargetY = 0;
        }
    }

    update() {
        this.frame++;
        const now = Date.now();
        const t = this.frame * 0.025;

        // 0. Epic 3D Spiral Lift-off & Celebration Ascending Physics
        if (this.isVictorySpiral) {
            this.spiralProgress += 0.015;
            this.victoryHaloRot += 0.08;

            // Spiral trajectory: 2 full rotations with graceful vertical parabola lift-off
            this.spiralOffsetX = Math.sin(this.spiralProgress * Math.PI * 4) * 75;
            this.spiralOffsetY = -Math.sin(this.spiralProgress * Math.PI) * 125;

            // Continuously emit rainbow stardust jet trail behind the ascending robot
            if (this.frame % 2 === 0) {
                const cx = this.width / 2 + this.driftX + this.spiralOffsetX;
                const cy = this.height * 0.48 + this.driftY + this.spiralOffsetY;
                this.celebrateParticles.push({
                    x: cx + (Math.random() - 0.5) * 40,
                    y: cy + 70,
                    vx: (Math.random() - 0.5) * 3,
                    vy: Math.random() * 4 + 2,
                    size: Math.random() * 7 + 3,
                    color: ['#FBBF24', '#00F0FF', '#F43F5E', '#A855F7'][Math.floor(Math.random() * 4)],
                    alpha: 1.0,
                    vRot: (Math.random() - 0.5) * 0.2,
                    rot: Math.random() * Math.PI * 2,
                    shape: 'STAR'
                });
            }

            if (this.spiralProgress >= 1.0) {
                this.isVictorySpiral = false;
                this.spiralProgress = 0;
                this.spiralOffsetX = 0;
                this.spiralOffsetY = 0;
                this.currentGesture = 'IDLE';
                this.expression = 'HAPPY';
            }
        } else {
            this.spiralOffsetX = 0;
            this.spiralOffsetY = 0;
        }

        // 1. Periodic Playful 3D Somersault Spin (Every 12s - 18s)
        if (now - this.lastAutoSpinTime > this.nextAutoSpinInterval) {
            this.triggerSpin();
            this.lastAutoSpinTime = now;
            this.nextAutoSpinInterval = 13000 + Math.random() * 8000;
        }

        // 2. Dynamic Random Waypoint Roaming (Glides organically across safe canvas bounds)
        if (this.isAutoRoam) {
            if (now - this.lastRoamChange > this.nextRoamInterval) {
                this.roamTargetX = (Math.random() - 0.5) * 120;
                this.roamTargetY = (Math.random() - 0.5) * 90;
                this.lastRoamChange = now;
                this.nextRoamInterval = 3200 + Math.random() * 2400;
            }
        } else {
            this.roamTargetX = 0;
            this.roamTargetY = 0;
        }

        // 3. Organic Double-Harmonic + Wide Dynamic Roam Physics
        const waveX = Math.sin(t * 0.45) * 32 + Math.cos(t * 0.22) * 20;
        const waveY = Math.cos(t * 0.38) * 26 + Math.sin(t * 0.18) * 16;

        this.currentOffsetX += ((this.targetOffsetX + this.roamTargetX) - this.currentOffsetX) * 0.05;
        this.currentOffsetY += ((this.targetOffsetY + this.roamTargetY) - this.currentOffsetY) * 0.05;

        const nextDriftX = waveX + this.currentOffsetX;
        const nextDriftY = waveY + this.currentOffsetY;

        this.velX = nextDriftX - this.driftX;
        this.velY = nextDriftY - this.driftY;
        this.driftX = nextDriftX;
        this.driftY = nextDriftY;

        // Dynamic 3D Flight Banking & Roll into velocity (+-14 deg dynamic roll)
        const targetTilt = (this.velX * 0.11) + Math.sin(t * 0.35) * 0.06;
        this.driftTilt += (targetTilt - this.driftTilt) * 0.10;
        this.driftScale = 1.0 + Math.sin(t * 0.28) * 0.035;

        // 4. 360-Degree 3D Somersault Spin Execution
        if (this.isSpinning) {
            this.spinProgress += this.spinSpeed;
            if (this.spinProgress >= 1.0) {
                this.spinProgress = 0;
                this.isSpinning = false;
                if (this.currentGesture === 'CELEBRATE') {
                    this.currentGesture = 'IDLE';
                    this.expression = 'HAPPY';
                }
            }
        }

        // 3. Kawaii Blink Cycle (Randomized interval 2.5s - 4.2s)
        if (now - this.lastBlinkTime > this.nextBlinkInterval) {
            this.blinkProgress = 1.0;
            this.lastBlinkTime = now;
            this.nextBlinkInterval = 2500 + Math.random() * 1700;
        }
        if (this.blinkProgress > 0) {
            this.blinkProgress -= 0.16;
            if (this.blinkProgress < 0) this.blinkProgress = 0;
        }

        // 4. Curious Eye Pupil Roaming
        if (now - this.lastPupilLookTime > 2200) {
            this.lastPupilLookTime = now + Math.random() * 1200;
            this.pupilTargetX = (Math.random() - 0.5) * 5;
            this.pupilTargetY = (Math.random() - 0.5) * 4;
        }
        this.eyePupilX += (this.pupilTargetX - this.eyePupilX) * 0.08;
        this.eyePupilY += (this.pupilTargetY - this.eyePupilY) * 0.08;

        // 5. Lip-Sync & 5-Bar Equalizer Waveform Dancing
        if (this.isSpeaking) {
            const targetMouth = Math.sin(this.frame * 0.45) * 0.5 + 0.5;
            this.mouthLevel += (targetMouth - this.mouthLevel) * 0.45;
            this.blushGlow = 0.85 + Math.sin(this.frame * 0.12) * 0.15;

            // Equalizer dancing
            for (let b = 0; b < 5; b++) {
                const amp = Math.sin(this.frame * 0.5 + b * 1.2) * 0.5 + 0.5;
                this.equalizerBars[b] += (amp - this.equalizerBars[b]) * 0.5;
            }
        } else {
            this.mouthLevel += (0 - this.mouthLevel) * 0.25;
            this.blushGlow = 0.55 + Math.sin(this.frame * 0.05) * 0.1;
            for (let b = 0; b < 5; b++) {
                this.equalizerBars[b] += (0.15 - this.equalizerBars[b]) * 0.2;
            }
        }

        // 6. Bouncy Levitation & Ear Wobble
        this.hoverOffset = Math.sin(this.frame * 0.055) * 14;
        this.earWobble = Math.sin(this.frame * 0.09) * 8 + this.headTilt * 28;
        this.headTilt += (this.headTargetTilt - this.headTilt) * 0.12;
        this.armWave = Math.sin(this.frame * 0.08) * 10;

        // 7. Generate Bubble Particles Trail under Thrusters
        const cx = this.width / 2 + this.driftX;
        const cy = this.height * 0.48 + this.hoverOffset + this.driftY;
        
        if (this.frame % 3 === 0) {
            this.bubbleParticles.push({
                x: cx + (Math.random() - 0.5) * 36,
                y: cy + 130 + (Math.random() * 10),
                vx: (Math.random() - 0.5) * 1.5,
                vy: Math.random() * 1.8 + 1.2,
                radius: Math.random() * 5 + 3,
                alpha: 0.85,
                wobbleSpeed: Math.random() * 0.1 + 0.05,
                wobbleAmp: Math.random() * 2 + 1
            });
        }

        // Update Bubble Particles
        for (let i = this.bubbleParticles.length - 1; i >= 0; i--) {
            const b = this.bubbleParticles[i];
            b.x += b.vx + Math.sin(this.frame * b.wobbleSpeed) * 0.4;
            b.y += b.vy;
            b.alpha -= 0.016;
            b.radius *= 0.985;
            if (b.alpha <= 0 || b.radius <= 1) {
                this.bubbleParticles.splice(i, 1);
            }
        }

        // Update Celebration Particles
        for (let i = this.celebrateParticles.length - 1; i >= 0; i--) {
            const p = this.celebrateParticles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.vy += 0.16;
            p.rot += p.vRot;
            p.alpha -= 0.018;
            if (p.alpha <= 0) this.celebrateParticles.splice(i, 1);
        }
    }

    draw() {
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.width, this.height);

        const cx = this.width / 2;
        const cy = this.height * 0.48 + this.hoverOffset;

        ctx.save();
        
        // Apply Global Organic Drift & Tilt + 3D Victory Spiral
        ctx.translate(cx + this.driftX + this.spiralOffsetX, cy + this.driftY + this.spiralOffsetY);
        ctx.rotate(this.driftTilt);
        ctx.scale(this.driftScale, this.driftScale);

        // Apply 3D Somersault Spin if active
        if (this.isSpinning) {
            const spinAngle = this.spinProgress * Math.PI * 2;
            const spinScaleY = Math.cos(spinAngle);
            ctx.scale(1.0, spinScaleY);
            ctx.rotate(Math.sin(spinAngle) * 0.2);
        }

        ctx.translate(-cx, -cy);

        // 1. Dual Thruster Glow Field & Soft Floor Shadow
        this.drawHoverEffects(ctx, cx, cy);

        // 2. Continuous Bubble Particles Trail
        this.drawBubbleTrail(ctx);

        // 3. Cute Chubby Ceramic Body with SCMD Glowing Shield
        this.drawChibiBody(ctx, cx, cy);

        // 4. Head & Kawaii Visor Face (Head Tilt)
        ctx.save();
        ctx.translate(cx, cy - 65);
        ctx.rotate(this.headTilt);
        ctx.translate(-cx, -(cy - 65));

        // 4a. Cute Bunny Pod Antennas with Inertia Wobble
        this.drawCuteEars(ctx, cx, cy - 65);

        // 4b. Plump Glossy Ceramic Head
        this.drawCuteHead(ctx, cx, cy - 65);

        // 4c. Expressive OLED Screen, Eyes, Blush & 5-Bar Equalizer Voice
        this.drawKawaiiVisorFace(ctx, cx, cy - 65);

        // 4d. Royal Golden Crown & Rotating Victory Halo when celebrating
        if (this.isVictorySpiral || this.expression === 'CELEBRATE') {
            this.drawGoldenCrownAndHalo(ctx, cx, cy - 65);
            this.drawVictoryBanner(ctx, cx, cy - 175);
        }

        ctx.restore();

        // 5. Chubby Floating Arms & Gestures
        this.drawArmsAndGestures(ctx, cx, cy);

        // 6. Celebration Burst Particles
        this.drawCelebrateParticles(ctx);

        ctx.restore();
    }

    drawHoverEffects(ctx, cx, cy) {
        ctx.save();

        // Floor Shadow
        const shadowY = cy + 185;
        const sScale = 1.0 - (this.hoverOffset / 32);
        const shadowGrad = ctx.createRadialGradient(cx, shadowY, 4, cx, shadowY, 72 * sScale);
        shadowGrad.addColorStop(0, 'rgba(15, 23, 42, 0.45)');
        shadowGrad.addColorStop(0.5, 'rgba(15, 23, 42, 0.15)');
        shadowGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');

        ctx.fillStyle = shadowGrad;
        ctx.beginPath();
        ctx.ellipse(cx, shadowY, 72 * sScale, 19 * sScale, 0, 0, Math.PI * 2);
        ctx.fill();

        // Dual Glowing Thruster Jets
        const jetY = cy + 138;
        const jetLX = cx - 22;
        const jetRX = cx + 22;

        [jetLX, jetRX].forEach(jx => {
            const thrusterGrad = ctx.createRadialGradient(jx, jetY, 2, jx, jetY, 36);
            thrusterGrad.addColorStop(0, this.p.cyanCore);
            thrusterGrad.addColorStop(0.4, this.p.thrusterGlow);
            thrusterGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
            ctx.fillStyle = thrusterGrad;
            ctx.beginPath();
            ctx.arc(jx, jetY, 36, 0, Math.PI * 2);
            ctx.fill();
        });

        ctx.restore();
    }

    drawBubbleTrail(ctx) {
        ctx.save();
        for (const b of this.bubbleParticles) {
            ctx.globalAlpha = b.alpha;
            
            // Outer glowing bubble ring
            ctx.strokeStyle = this.p.bubbleBorder;
            ctx.lineWidth = 1.5;
            ctx.fillStyle = this.p.bubbleInside;
            ctx.beginPath();
            ctx.arc(b.x, b.y, b.radius, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();

            // Tiny specular reflection dot
            ctx.fillStyle = '#FFFFFF';
            ctx.beginPath();
            ctx.arc(b.x - b.radius * 0.35, b.y - b.radius * 0.35, b.radius * 0.28, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }

    drawChibiBody(ctx, cx, cy) {
        ctx.save();
        const p = this.p;

        // 1. Dark Metallic Neck Joint
        ctx.fillStyle = p.botDarkMetal;
        ctx.beginPath();
        ctx.ellipse(cx, cy - 14, 28, 10, 0, 0, Math.PI * 2);
        ctx.fill();

        // 2. Chubby Ceramic Egg Pod Body
        const bodyGrad = ctx.createRadialGradient(cx - 24, cy + 28, 12, cx, cy + 55, 82);
        bodyGrad.addColorStop(0, p.botWhiteHigh);
        bodyGrad.addColorStop(0.38, p.botWhiteMid);
        bodyGrad.addColorStop(0.85, p.botWhiteBase);
        bodyGrad.addColorStop(1, p.botShadow);
        ctx.fillStyle = bodyGrad;

        ctx.beginPath();
        ctx.moveTo(cx - 58, cy + 12);
        ctx.bezierCurveTo(cx - 74, cy + 65, cx - 60, cy + 120, cx, cy + 142);
        ctx.bezierCurveTo(cx + 60, cy + 120, cx + 74, cy + 65, cx + 58, cy + 12);
        ctx.bezierCurveTo(cx + 38, cy - 4, cx - 38, cy - 4, cx - 58, cy + 12);
        ctx.closePath();
        ctx.fill();

        // 3D Specular Highlight Arc
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.92)';
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.arc(cx - 32, cy + 46, 25, Math.PI * 0.85, Math.PI * 1.55);
        ctx.stroke();

        // 3. OFFICIAL SCMD GLOWING SHIELD LOGO ON CHEST
        this.drawSCMDLogo(ctx, cx, cy + 52, 23);

        ctx.restore();
    }

    drawSCMDLogo(ctx, x, y, size) {
        ctx.save();
        const p = this.p;

        // Shield Bezel Background
        ctx.fillStyle = p.scmdShieldBg;
        ctx.beginPath();
        this.createShieldPath(ctx, x, y, size);
        ctx.fill();

        // Shield Glowing Cyan Rim
        ctx.strokeStyle = p.scmdShieldCyan;
        ctx.lineWidth = 2.4;
        ctx.shadowColor = p.scmdShieldCyan;
        ctx.shadowBlur = this.isSpeaking ? 14 : 7;
        ctx.beginPath();
        this.createShieldPath(ctx, x, y, size);
        ctx.stroke();
        ctx.shadowBlur = 0;

        // Geometric Stylized 'S' Emblem
        const sScale = size * 0.55;
        ctx.fillStyle = '#FFFFFF';
        ctx.strokeStyle = p.scmdShieldCyan;
        ctx.lineWidth = 2.2;
        ctx.lineJoin = 'miter';

        ctx.beginPath();
        ctx.moveTo(x + sScale * 0.55, y - sScale * 0.65);
        ctx.lineTo(x - sScale * 0.45, y - sScale * 0.65);
        ctx.lineTo(x - sScale * 0.75, y - sScale * 0.1);
        ctx.lineTo(x + sScale * 0.45, y + sScale * 0.05);
        ctx.lineTo(x + sScale * 0.75, y + sScale * 0.65);
        ctx.lineTo(x - sScale * 0.55, y + sScale * 0.65);
        ctx.lineTo(x - sScale * 0.75, y + sScale * 0.35);
        ctx.stroke();

        // Glowing core dot
        ctx.fillStyle = p.scmdShieldCyan;
        ctx.shadowColor = p.scmdShieldCyan;
        ctx.shadowBlur = 6;
        ctx.beginPath();
        ctx.arc(x, y + sScale * 0.05, 2.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }

    createShieldPath(ctx, x, y, r) {
        ctx.moveTo(x, y - r);
        ctx.lineTo(x + r * 0.85, y - r * 0.55);
        ctx.lineTo(x + r * 0.85, y + r * 0.35);
        ctx.lineTo(x, y + r * 1.05);
        ctx.lineTo(x - r * 0.85, y + r * 0.35);
        ctx.lineTo(x - r * 0.85, y - r * 0.55);
        ctx.closePath();
    }

    drawCuteHead(ctx, cx, headY) {
        ctx.save();
        const p = this.p;

        const headGrad = ctx.createRadialGradient(cx - 28, headY - 28, 18, cx, headY, 88);
        headGrad.addColorStop(0, p.botWhiteHigh);
        headGrad.addColorStop(0.35, p.botWhiteMid);
        headGrad.addColorStop(0.85, p.botWhiteBase);
        headGrad.addColorStop(1, p.botShadow);

        ctx.fillStyle = headGrad;
        ctx.beginPath();
        ctx.ellipse(cx, headY, 82, 76, 0, 0, Math.PI * 2);
        ctx.fill();

        // Glossy Highlight Arc
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.95)';
        ctx.lineWidth = 4.5;
        ctx.beginPath();
        ctx.arc(cx - 34, headY - 36, 35, Math.PI * 1.1, Math.PI * 1.6);
        ctx.stroke();

        ctx.restore();
    }

    drawCuteEars(ctx, cx, headY) {
        ctx.save();
        const p = this.p;
        const wobble = this.earWobble;

        // Left Cute Bunny / Pod Ear
        const earLX = cx - 80;
        const earLY = headY - 32 + wobble;

        ctx.fillStyle = p.botDarkMetal;
        ctx.beginPath();
        ctx.arc(earLX + 8, earLY + 14, 13, 0, Math.PI * 2);
        ctx.fill();

        const earGradL = ctx.createRadialGradient(earLX - 4, earLY - 6, 4, earLX, earLY, 22);
        earGradL.addColorStop(0, p.botWhiteHigh);
        earGradL.addColorStop(0.7, p.botWhiteBase);
        earGradL.addColorStop(1, p.botShadow);
        ctx.fillStyle = earGradL;
        ctx.beginPath();
        ctx.ellipse(earLX - 6, earLY, 16, 29, -0.5, 0, Math.PI * 2);
        ctx.fill();

        // Glowing Cyan Ear Tip
        ctx.fillStyle = p.cyanCore;
        ctx.shadowColor = p.cyanCore;
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ctx.arc(earLX - 17, earLY - 17, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;

        // Right Cute Bunny / Pod Ear
        const earRX = cx + 80;
        const earRY = headY - 32 - wobble;

        ctx.fillStyle = p.botDarkMetal;
        ctx.beginPath();
        ctx.arc(earRX - 8, earRY + 14, 13, 0, Math.PI * 2);
        ctx.fill();

        const earGradR = ctx.createRadialGradient(earRX + 4, earRY - 6, 4, earRX, earRY, 22);
        earGradR.addColorStop(0, p.botWhiteHigh);
        earGradR.addColorStop(0.7, p.botWhiteBase);
        earGradR.addColorStop(1, p.botShadow);
        ctx.fillStyle = earGradR;
        ctx.beginPath();
        ctx.ellipse(earRX + 6, earRY, 16, 29, 0.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = p.cyanCore;
        ctx.shadowColor = p.cyanCore;
        ctx.shadowBlur = 8;
        ctx.beginPath();
        ctx.arc(earRX + 17, earRY - 17, 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }

    drawKawaiiVisorFace(ctx, cx, headY) {
        ctx.save();
        const p = this.p;

        // 1. Curved OLED Glass Visor Screen
        const vWidth = 60;
        const vHeight = 39;
        const vY = headY + 4;

        ctx.fillStyle = p.visorBlack;
        ctx.beginPath();
        ctx.roundRect(cx - vWidth, vY - vHeight, vWidth * 2, vHeight * 2, 28);
        ctx.fill();

        // Metallic Rim
        ctx.strokeStyle = p.botDarkMetal;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.roundRect(cx - vWidth, vY - vHeight, vWidth * 2, vHeight * 2, 28);
        ctx.stroke();

        // Glass Gloss Arc Reflection
        ctx.fillStyle = p.visorGlass;
        ctx.beginPath();
        ctx.ellipse(cx - 24, vY - 16, 24, 10, -0.25, 0, Math.PI * 2);
        ctx.fill();

        // 2. Rosy Airbrush Blush on Visor Cheeks
        const blushAlpha = this.blushGlow;
        ctx.fillStyle = `rgba(251, 113, 133, ${blushAlpha * 0.8})`;
        ctx.beginPath();
        ctx.ellipse(cx - 38, vY + 12, 11, 7, 0, 0, Math.PI * 2);
        ctx.ellipse(cx + 38, vY + 12, 11, 7, 0, 0, Math.PI * 2);
        ctx.fill();

        // 3. Expressive Cyan LED Eyes System
        const eyeOffset = 25;
        const eyeY = vY - 4;

        if (this.blinkProgress > 0.45) {
            // Cute Blink Lines
            ctx.strokeStyle = p.cyanCore;
            ctx.lineWidth = 4.5;
            ctx.lineCap = 'round';
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 10;

            ctx.beginPath();
            ctx.moveTo(cx - eyeOffset - 10, eyeY);
            ctx.lineTo(cx - eyeOffset + 10, eyeY);
            ctx.moveTo(cx + eyeOffset - 10, eyeY);
            ctx.lineTo(cx + eyeOffset + 10, eyeY);
            ctx.stroke();
            ctx.shadowBlur = 0;

        } else if (this.expression === 'HAPPY') {
            // Joyful Curved Arcs `^ ^`
            ctx.strokeStyle = p.cyanCore;
            ctx.lineWidth = 5.2;
            ctx.lineCap = 'round';
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 14;

            ctx.beginPath();
            ctx.arc(cx - eyeOffset, eyeY + 6, 12, Math.PI * 1.15, Math.PI * 1.85);
            ctx.arc(cx + eyeOffset, eyeY + 6, 12, Math.PI * 1.15, Math.PI * 1.85);
            ctx.stroke();
            ctx.shadowBlur = 0;

        } else if (this.expression === 'CELEBRATE') {
            // 4-Point Star Eyes
            ctx.fillStyle = p.goldStar;
            ctx.shadowColor = p.goldStar;
            ctx.shadowBlur = 16;
            this.drawStar(ctx, cx - eyeOffset, eyeY, 4, 14, 5);
            this.drawStar(ctx, cx + eyeOffset, eyeY, 4, 14, 5);
            ctx.shadowBlur = 0;

        } else if (this.expression === 'WINK') {
            // Left Eye Open, Right Eye Winking
            ctx.fillStyle = p.cyanCore;
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 12;
            ctx.beginPath();
            ctx.ellipse(cx - eyeOffset + this.eyePupilX, eyeY + this.eyePupilY, 9, 15, -0.06, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = p.cyanCore;
            ctx.lineWidth = 4.5;
            ctx.beginPath();
            ctx.arc(cx + eyeOffset, eyeY + 6, 12, Math.PI * 1.15, Math.PI * 1.85);
            ctx.stroke();
            ctx.shadowBlur = 0;

        } else {
            // Big Sparkling Anime Eyes with Curious Pupil Roaming
            ctx.fillStyle = p.cyanCore;
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 12;

            const px = this.eyePupilX;
            const py = this.eyePupilY;

            ctx.beginPath();
            ctx.ellipse(cx - eyeOffset + px, eyeY + py, 9.5, 15.5, -0.06, 0, Math.PI * 2);
            ctx.fill();

            ctx.beginPath();
            ctx.ellipse(cx + eyeOffset + px, eyeY + py, 9.5, 15.5, 0.06, 0, Math.PI * 2);
            ctx.fill();
            ctx.shadowBlur = 0;

            // Double Specular Sparkles
            ctx.fillStyle = '#FFFFFF';
            ctx.beginPath();
            ctx.arc(cx - eyeOffset + px - 3, eyeY + py - 5, 3.8, 0, Math.PI * 2);
            ctx.arc(cx + eyeOffset + px - 3, eyeY + py - 5, 3.8, 0, Math.PI * 2);
            ctx.fill();

            ctx.beginPath();
            ctx.arc(cx - eyeOffset + px + 3, eyeY + py + 5, 2.2, 0, Math.PI * 2);
            ctx.arc(cx + eyeOffset + px + 3, eyeY + py + 5, 2.2, 0, Math.PI * 2);
            ctx.fill();
        }

        // 4. LED Equalizer Voice Mouth / Cat-Smile `:3`
        const mouthY = vY + 19;

        if (this.isSpeaking || this.mouthLevel > 0.1) {
            // 5-Bar Dancing Equalizer Visualizer
            const barW = 3.2;
            const barGap = 3.8;
            const totalW = (5 * barW) + (4 * barGap);
            const startX = cx - (totalW / 2) + (barW / 2);

            ctx.strokeStyle = p.cyanCore;
            ctx.lineWidth = barW;
            ctx.lineCap = 'round';
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 10;

            for (let b = 0; b < 5; b++) {
                const bx = startX + b * (barW + barGap);
                const bH = 3 + this.equalizerBars[b] * 12;
                ctx.beginPath();
                ctx.moveTo(bx, mouthY - (bH / 2));
                ctx.lineTo(bx, mouthY + (bH / 2));
                ctx.stroke();
            }
            ctx.shadowBlur = 0;

        } else {
            // Cute Resting Cat-Smile `:3`
            ctx.strokeStyle = p.cyanCore;
            ctx.lineWidth = 2.8;
            ctx.lineCap = 'round';
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 6;

            ctx.beginPath();
            ctx.arc(cx - 5.5, mouthY - 2, 5.5, 0.1 * Math.PI, 0.85 * Math.PI);
            ctx.arc(cx + 5.5, mouthY - 2, 5.5, 0.15 * Math.PI, 0.9 * Math.PI);
            ctx.stroke();
            ctx.shadowBlur = 0;
        }

        ctx.restore();
    }

    drawArmsAndGestures(ctx, cx, cy) {
        ctx.save();
        const p = this.p;

        // Left Chubby Arm
        const leftShoulderX = cx - 56;
        const leftShoulderY = cy + 24;

        ctx.fillStyle = p.botDarkMetal;
        ctx.beginPath();
        ctx.arc(leftShoulderX, leftShoulderY, 11, 0, Math.PI * 2);
        ctx.fill();

        if (this.currentGesture === 'GREETING') {
            // Waving Hand
            const handX = cx - 76;
            const handY = cy - 18 + this.armWave;

            const armGradL = ctx.createRadialGradient(handX, handY, 4, handX, handY, 20);
            armGradL.addColorStop(0, p.botWhiteHigh);
            armGradL.addColorStop(0.7, p.botWhiteBase);
            armGradL.addColorStop(1, p.botShadow);
            ctx.fillStyle = armGradL;
            ctx.beginPath();
            ctx.ellipse(handX, handY, 14, 26, -0.45, 0, Math.PI * 2);
            ctx.fill();

        } else {
            // Resting Left Arm
            const handX = cx - 70;
            const handY = cy + 82;

            const armGradL = ctx.createRadialGradient(handX, handY, 4, handX, handY, 18);
            armGradL.addColorStop(0, p.botWhiteHigh);
            armGradL.addColorStop(0.7, p.botWhiteBase);
            armGradL.addColorStop(1, p.botShadow);
            ctx.fillStyle = armGradL;
            ctx.beginPath();
            ctx.ellipse(handX, handY, 14, 25, -0.28, 0, Math.PI * 2);
            ctx.fill();
        }

        // Right Arm & Gestures (Point Deal / Sign / Celebrate)
        const rightShoulderX = cx + 56;
        const rightShoulderY = cy + 24;

        ctx.fillStyle = p.botDarkMetal;
        ctx.beginPath();
        ctx.arc(rightShoulderX, rightShoulderY, 11, 0, Math.PI * 2);
        ctx.fill();

        if (this.currentGesture === 'POINT_PRODUCT' || this.currentGesture === 'RAISE_SIGN') {
            // Raised Arm Pointing towards Price Card
            const handX = cx + 80;
            const handY = cy - 28 + this.armWave * 0.6;

            const armGradR = ctx.createRadialGradient(handX, handY + 32, 4, handX, handY + 32, 22);
            armGradR.addColorStop(0, p.botWhiteHigh);
            armGradR.addColorStop(0.7, p.botWhiteBase);
            armGradR.addColorStop(1, p.botShadow);
            ctx.fillStyle = armGradR;
            ctx.beginPath();
            ctx.ellipse(handX - 8, handY + 36, 14, 28, 0.48, 0, Math.PI * 2);
            ctx.fill();

            // Pointing Hand with Cyan Beacon
            ctx.fillStyle = p.botWhiteMid;
            ctx.beginPath();
            ctx.arc(handX, handY, 13, 0, Math.PI * 2);
            ctx.fill();

            // Glowing Fingertip Beacon
            ctx.fillStyle = p.cyanCore;
            ctx.shadowColor = p.cyanCore;
            ctx.shadowBlur = 12;
            ctx.beginPath();
            ctx.arc(handX + 6, handY - 10, 5, 0, Math.PI * 2);
            ctx.fill();
            ctx.shadowBlur = 0;

        } else if (this.currentGesture === 'CELEBRATE') {
            // Both hands raised high celebrating
            const handX = cx + 84;
            const handY = cy - 24 + this.armWave;

            const armGradR = ctx.createRadialGradient(handX, handY, 4, handX, handY, 18);
            armGradR.addColorStop(0, p.botWhiteHigh);
            armGradR.addColorStop(0.7, p.botWhiteBase);
            armGradR.addColorStop(1, p.botShadow);
            ctx.fillStyle = armGradR;
            ctx.beginPath();
            ctx.ellipse(handX, handY, 14, 28, 0.45, 0, Math.PI * 2);
            ctx.fill();

        } else {
            // Resting Right Arm
            const handX = cx + 70;
            const handY = cy + 82;

            const armGradR = ctx.createRadialGradient(handX, handY, 4, handX, handY, 18);
            armGradR.addColorStop(0, p.botWhiteHigh);
            armGradR.addColorStop(0.7, p.botWhiteBase);
            armGradR.addColorStop(1, p.botShadow);
            ctx.fillStyle = armGradR;
            ctx.beginPath();
            ctx.ellipse(handX, handY, 14, 25, 0.28, 0, Math.PI * 2);
            ctx.fill();
        }

        ctx.restore();
    }

    drawCelebrateParticles(ctx) {
        ctx.save();
        for (const p of this.celebrateParticles) {
            ctx.globalAlpha = p.alpha;
            ctx.fillStyle = p.color;
            ctx.save();
            ctx.translate(p.x, p.y);
            ctx.rotate(p.rot);
            if (p.shape === 'STAR') {
                this.drawStar(ctx, 0, 0, 5, p.size, p.size * 0.45);
            } else {
                ctx.beginPath();
                ctx.arc(0, 0, p.size / 2, 0, Math.PI * 2);
                ctx.fill();
            }
            ctx.restore();
        }
        ctx.restore();
    }

    drawGoldenCrownAndHalo(ctx, cx, headY) {
        ctx.save();

        // 1. Rotating Golden Victory Halo
        ctx.save();
        ctx.translate(cx, headY - 60);
        ctx.rotate(this.victoryHaloRot);
        ctx.strokeStyle = '#FBBF24';
        ctx.shadowColor = '#F59E0B';
        ctx.shadowBlur = 16;
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.ellipse(0, 0, 48, 16, 0, 0, Math.PI * 2);
        ctx.stroke();

        // Little halo stars
        for (let i = 0; i < 4; i++) {
            const angle = (i * Math.PI / 2);
            const sx = Math.cos(angle) * 48;
            const sy = Math.sin(angle) * 16;
            ctx.fillStyle = '#FFFFFF';
            this.drawStar(ctx, sx, sy, 4, 6, 2.5);
        }
        ctx.restore();

        // 2. Royal Golden Crown
        const crownY = headY - 74;
        const crownGrad = ctx.createLinearGradient(cx - 30, crownY, cx + 30, crownY);
        crownGrad.addColorStop(0, '#F59E0B');
        crownGrad.addColorStop(0.5, '#FDE047');
        crownGrad.addColorStop(1, '#D97706');

        ctx.fillStyle = crownGrad;
        ctx.strokeStyle = '#FBBF24';
        ctx.lineWidth = 2.5;
        ctx.shadowColor = '#FBBF24';
        ctx.shadowBlur = 14;

        ctx.beginPath();
        ctx.moveTo(cx - 28, crownY + 12);
        ctx.lineTo(cx - 28, crownY - 14);
        ctx.lineTo(cx - 14, crownY + 2);
        ctx.lineTo(cx, crownY - 22);
        ctx.lineTo(cx + 14, crownY + 2);
        ctx.lineTo(cx + 28, crownY - 14);
        ctx.lineTo(cx + 28, crownY + 12);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        // Crown Jewels (Ruby, Emerald, Sapphire)
        ctx.fillStyle = '#EF4444'; // Center Ruby
        ctx.beginPath();
        ctx.arc(cx, crownY - 22, 4.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#10B981'; // Left Emerald
        ctx.beginPath();
        ctx.arc(cx - 28, crownY - 14, 3.8, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#3B82F6'; // Right Sapphire
        ctx.beginPath();
        ctx.arc(cx + 28, crownY - 14, 3.8, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }

    drawVictoryBanner(ctx, cx, y) {
        ctx.save();
        const buyer = (this.spiralBuyerName || 'QUÝ KHÁCH').toUpperCase();
        const text = `👑 VINH DANH ${buyer} 👑`;
        
        ctx.font = 'bold 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
        const textWidth = ctx.measureText(text).width;
        const padX = 16;
        const boxWidth = textWidth + padX * 2;
        const boxHeight = 28;

        // Banner Glowing Box
        const grad = ctx.createLinearGradient(cx - boxWidth/2, y, cx + boxWidth/2, y);
        grad.addColorStop(0, '#B45309');
        grad.addColorStop(0.5, '#F59E0B');
        grad.addColorStop(1, '#B45309');

        ctx.fillStyle = grad;
        ctx.strokeStyle = '#FEF08A';
        ctx.lineWidth = 2.5;
        ctx.shadowColor = '#FBBF24';
        ctx.shadowBlur = 16;

        ctx.beginPath();
        ctx.roundRect(cx - boxWidth/2, y - boxHeight/2, boxWidth, boxHeight, 14);
        ctx.fill();
        ctx.stroke();

        // Text
        ctx.fillStyle = '#FFFFFF';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.shadowColor = '#000000';
        ctx.shadowBlur = 4;
        ctx.fillText(text, cx, y);

        ctx.restore();
    }

    drawStar(ctx, cx, cy, spikes, outerRadius, innerRadius) {
        let rot = Math.PI / 2 * 3;
        let x = cx;
        let y = cy;
        const step = Math.PI / spikes;

        ctx.beginPath();
        ctx.moveTo(cx, cy - outerRadius);
        for (let i = 0; i < spikes; i++) {
            x = cx + Math.cos(rot) * outerRadius;
            y = cy + Math.sin(rot) * outerRadius;
            ctx.lineTo(x, y);
            rot += step;

            x = cx + Math.cos(rot) * innerRadius;
            y = cy + Math.sin(rot) * innerRadius;
            ctx.lineTo(x, y);
            rot += step;
        }
        ctx.lineTo(cx, cy - outerRadius);
        ctx.closePath();
        ctx.fill();
    }
}

if (typeof window !== 'undefined') {
    window.VirtualMCRenderer = VirtualMCRenderer;
    window.triggerMCSpin = function() {
        if (window.__activeMCRenderer) {
            window.__activeMCRenderer.triggerSpin();
        }
    };
    window.triggerVictoryCelebration = function(buyerName) {
        if (window.__activeMCRenderer) {
            window.__activeMCRenderer.triggerVictoryCelebration(buyerName);
        }
    };
    window.setMCRoamMode = function(enabled) {
        if (window.__activeMCRenderer) {
            window.__activeMCRenderer.setRoamMode(enabled);
        }
    };
}
