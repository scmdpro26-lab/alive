/**
 * AI Virtual MC Renderer (Interactive Canvas 2D/Vector Animation Engine)
 * Handles realistic idle breathing, blinking, gesture transitions, and real-time lip-sync.
 */

class VirtualMCRenderer {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.width = canvas.width;
        this.height = canvas.height;

        // State
        this.isSpeaking = false;
        this.currentGesture = 'IDLE'; // IDLE, CELEBRATE, POINT_RIGHT, GREETING, PRESENT_PRODUCT
        this.expression = 'HAPPY';    // HAPPY, SURPRISED, NORMAL

        // Animation counters
        this.frame = 0;
        this.blinkProgress = 0;
        this.lastBlinkTime = Date.now();
        this.mouthOpen = 0;
        this.celebrateBounce = 0;
        this.armAngle = 0;

        // Particles
        this.particles = [];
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
        this.isSpeaking = telemetry.assistant_state === 'SPEAKING' || !!telemetry.current_audio_action_id;
        
        const mcAction = telemetry.current_mc_action_id || telemetry.mc_state;
        if (mcAction && mcAction.includes('CELEBRATE')) {
            this.currentGesture = 'CELEBRATE';
            this.expression = 'HAPPY';
        } else if (mcAction && (mcAction.includes('POINT') || mcAction.includes('PRESENT'))) {
            this.currentGesture = 'POINT_RIGHT';
            this.expression = 'HAPPY';
        } else {
            this.currentGesture = 'IDLE';
            this.expression = 'NORMAL';
        }
    }

    triggerCelebration() {
        this.currentGesture = 'CELEBRATE';
        this.expression = 'HAPPY';
        // Spawn sparkle particles
        for (let i = 0; i < 20; i++) {
            this.particles.push({
                x: this.width / 2 + (Math.random() - 0.5) * 200,
                y: this.height * 0.4 + (Math.random() - 0.5) * 100,
                vx: (Math.random() - 0.5) * 4,
                vy: -Math.random() * 4 - 2,
                size: Math.random() * 6 + 3,
                color: ['#F59E0B', '#EC4899', '#38BDF8', '#10B981'][Math.floor(Math.random() * 4)],
                alpha: 1.0,
            });
        }
    }

    update() {
        this.frame++;
        const now = Date.now();

        // 1. Blinking cycle (every 3.5 seconds)
        if (now - this.lastBlinkTime > 3500) {
            this.blinkProgress = 1;
            this.lastBlinkTime = now + Math.random() * 1000;
        }
        if (this.blinkProgress > 0) {
            this.blinkProgress -= 0.15;
            if (this.blinkProgress < 0) this.blinkProgress = 0;
        }

        // 2. Lip-Sync mouth animation
        if (this.isSpeaking) {
            this.mouthOpen = (Math.sin(this.frame * 0.35) * 0.5 + 0.5) * 0.8 + (Math.sin(this.frame * 0.7) * 0.2);
        } else {
            this.mouthOpen = Math.max(0, this.mouthOpen - 0.1);
        }

        // 3. Celebrate bounce
        if (this.currentGesture === 'CELEBRATE') {
            this.celebrateBounce = Math.sin(this.frame * 0.25) * 12;
            if (Math.random() < 0.15) this.triggerCelebration();
        } else {
            this.celebrateBounce = 0;
        }

        // 4. Update particles
        for (let i = this.particles.length - 1; i >= 0; i--) {
            const p = this.particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.alpha -= 0.02;
            if (p.alpha <= 0) this.particles.splice(i, 1);
        }
    }

    draw() {
        const ctx = this.ctx;
        ctx.clearRect(0, 0, this.width, this.height);

        const breath = Math.sin(this.frame * 0.04) * 4;
        const centerX = this.width / 2;
        const centerY = this.height * 0.45 + breath + this.celebrateBounce;

        // Draw ambient glow
        const glowGrad = ctx.createRadialGradient(centerX, centerY, 50, centerX, centerY, 220);
        glowGrad.addColorStop(0, 'rgba(59, 130, 246, 0.18)');
        glowGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glowGrad;
        ctx.beginPath();
        ctx.arc(centerX, centerY, 220, 0, Math.PI * 2);
        ctx.fill();

        // 1. Body & Outfit
        this.drawBody(ctx, centerX, centerY);

        // 2. Head, Hair & Neck
        this.drawHead(ctx, centerX, centerY);

        // 3. Face (Eyes, Eyebrows, Nose, Mouth, Blush)
        this.drawFace(ctx, centerX, centerY);

        // 4. Broadcast Headset Microphone
        this.drawHeadset(ctx, centerX, centerY);

        // 5. Arms & Gestures
        this.drawArms(ctx, centerX, centerY);

        // 6. Particles
        this.drawParticles(ctx);
    }

    drawBody(ctx, x, y) {
        ctx.save();

        // Shoulders / Blazer Jacket
        ctx.fillStyle = '#1E293B';
        ctx.beginPath();
        ctx.ellipse(x, y + 160, 110, 80, 0, 0, Math.PI * 2);
        ctx.fill();

        // Inner Top / Shirt
        ctx.fillStyle = '#3B82F6';
        ctx.beginPath();
        ctx.moveTo(x - 30, y + 100);
        ctx.lineTo(x + 30, y + 100);
        ctx.lineTo(x + 20, y + 160);
        ctx.lineTo(x - 20, y + 160);
        ctx.closePath();
        ctx.fill();

        // Collar
        ctx.strokeStyle = '#60A5FA';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(x - 25, y + 100);
        ctx.lineTo(x, y + 130);
        ctx.lineTo(x + 25, y + 100);
        ctx.stroke();

        // Neck
        ctx.fillStyle = '#FCD34D'; // warm skin tone
        ctx.fillRect(x - 18, y + 70, 36, 40);

        ctx.restore();
    }

    drawHead(ctx, x, y) {
        ctx.save();

        // Back Hair
        ctx.fillStyle = '#312E81'; // Stylish navy purple hair
        ctx.beginPath();
        ctx.arc(x, y + 15, 80, 0, Math.PI * 2);
        ctx.fill();

        // Face Shape
        ctx.fillStyle = '#FEF3C7'; // Soft peach skin
        ctx.beginPath();
        ctx.moveTo(x - 60, y);
        ctx.bezierCurveTo(x - 60, y + 80, x - 25, y + 95, x, y + 95);
        ctx.bezierCurveTo(x + 25, y + 95, x + 60, y + 80, x + 60, y);
        ctx.bezierCurveTo(x + 60, y - 60, x - 60, y - 60, x - 60, y);
        ctx.fill();

        // Front Hair Bangs
        ctx.fillStyle = '#3730A3';
        ctx.beginPath();
        ctx.moveTo(x - 65, y - 20);
        ctx.quadraticCurveTo(x - 20, y - 10, x - 10, y + 10);
        ctx.quadraticCurveTo(x + 10, y - 25, x + 65, y - 20);
        ctx.quadraticCurveTo(x + 40, y - 70, x, y - 70);
        ctx.quadraticCurveTo(x - 40, y - 70, x - 65, y - 20);
        ctx.fill();

        ctx.restore();
    }

    drawFace(ctx, x, y) {
        ctx.save();

        const eyeY = y + 15;
        const eyeOffset = 26;

        // Eyebrows
        ctx.strokeStyle = '#312E81';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        if (this.expression === 'HAPPY') {
            ctx.arc(x - eyeOffset, eyeY - 20, 15, Math.PI * 1.1, Math.PI * 1.9);
            ctx.arc(x + eyeOffset, eyeY - 20, 15, Math.PI * 1.1, Math.PI * 1.9);
        } else {
            ctx.moveTo(x - eyeOffset - 12, eyeY - 14);
            ctx.lineTo(x - eyeOffset + 12, eyeY - 16);
            ctx.moveTo(x + eyeOffset - 12, eyeY - 16);
            ctx.lineTo(x + eyeOffset + 12, eyeY - 14);
        }
        ctx.stroke();

        // Eyes (Blinking support)
        if (this.blinkProgress > 0.5) {
            // Closed eye line
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(x - eyeOffset, eyeY, 10, 0, Math.PI);
            ctx.arc(x + eyeOffset, eyeY, 10, 0, Math.PI);
            ctx.stroke();
        } else {
            // Open sparkling anime eyes
            this.drawSingleEye(ctx, x - eyeOffset, eyeY);
            this.drawSingleEye(ctx, x + eyeOffset, eyeY);
        }

        // Cheeks Blush
        ctx.fillStyle = 'rgba(244, 114, 182, 0.4)';
        ctx.beginPath();
        ctx.ellipse(x - 36, eyeY + 18, 12, 6, 0, 0, Math.PI * 2);
        ctx.ellipse(x + 36, eyeY + 18, 12, 6, 0, 0, Math.PI * 2);
        ctx.fill();

        // Nose
        ctx.fillStyle = '#F59E0B';
        ctx.beginPath();
        ctx.arc(x, eyeY + 22, 2.5, 0, Math.PI * 2);
        ctx.fill();

        // Mouth (Lip-Sync Morphing)
        this.drawMouth(ctx, x, eyeY + 45);

        ctx.restore();
    }

    drawSingleEye(ctx, ex, ey) {
        // Eye White
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.ellipse(ex, ey, 14, 16, 0, 0, Math.PI * 2);
        ctx.fill();

        // Iris
        const irisGrad = ctx.createLinearGradient(ex, ey - 12, ex, ey + 12);
        irisGrad.addColorStop(0, '#2563EB');
        irisGrad.addColorStop(1, '#06B6D4');
        ctx.fillStyle = irisGrad;
        ctx.beginPath();
        ctx.ellipse(ex, ey, 9, 12, 0, 0, Math.PI * 2);
        ctx.fill();

        // Pupil
        ctx.fillStyle = '#0F172A';
        ctx.beginPath();
        ctx.arc(ex, ey, 5, 0, Math.PI * 2);
        ctx.fill();

        // Eye Highlights
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(ex - 3, ey - 4, 3, 0, Math.PI * 2);
        ctx.arc(ex + 3, ey + 3, 1.5, 0, Math.PI * 2);
        ctx.fill();
    }

    drawMouth(ctx, x, y) {
        ctx.save();
        if (this.mouthOpen > 0.15) {
            // Open Mouth (Talking)
            const h = this.mouthOpen * 14;
            const w = 12 + this.mouthOpen * 6;

            ctx.fillStyle = '#BE123C'; // Inside mouth
            ctx.beginPath();
            ctx.ellipse(x, y + h / 2, w, h, 0, 0, Math.PI * 2);
            ctx.fill();

            // Teeth
            ctx.fillStyle = '#FFFFFF';
            ctx.beginPath();
            ctx.rect(x - w * 0.6, y, w * 1.2, h * 0.4);
            ctx.fill();

            // Tongue
            ctx.fillStyle = '#FB7185';
            ctx.beginPath();
            ctx.arc(x, y + h * 0.9, w * 0.6, Math.PI, Math.PI * 2);
            ctx.fill();
        } else {
            // Smiling mouth line
            ctx.strokeStyle = '#BE123C';
            ctx.lineWidth = 2.5;
            ctx.beginPath();
            ctx.arc(x, y - 4, 12, 0.2 * Math.PI, 0.8 * Math.PI);
            ctx.stroke();
        }
        ctx.restore();
    }

    drawHeadset(ctx, x, y) {
        ctx.save();
        // Headband
        ctx.strokeStyle = '#475569';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(x, y - 10, 72, Math.PI * 1.1, Math.PI * 1.9);
        ctx.stroke();

        // Earphone Cup
        ctx.fillStyle = '#3B82F6';
        ctx.beginPath();
        ctx.arc(x - 62, y + 10, 10, 0, Math.PI * 2);
        ctx.fill();

        // Mic boom extending to mouth
        ctx.strokeStyle = '#94A3B8';
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.moveTo(x - 62, y + 10);
        ctx.quadraticCurveTo(x - 50, y + 55, x - 18, y + 55);
        ctx.stroke();

        // Mic capsule with blue LED
        ctx.fillStyle = this.isSpeaking ? '#22C55E' : '#3B82F6';
        ctx.beginPath();
        ctx.arc(x - 16, y + 55, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }

    drawArms(ctx, x, y) {
        ctx.save();
        ctx.strokeStyle = '#FCD34D';
        ctx.lineWidth = 14;
        ctx.lineCap = 'round';

        if (this.currentGesture === 'CELEBRATE') {
            // Both hands up waving
            const wave = Math.sin(this.frame * 0.3) * 15;
            ctx.beginPath();
            ctx.moveTo(x - 80, y + 150);
            ctx.lineTo(x - 120, y + 50 + wave);
            ctx.moveTo(x + 80, y + 150);
            ctx.lineTo(x + 120, y + 50 - wave);
            ctx.stroke();

            // Draw open hands
            ctx.fillStyle = '#FCD34D';
            ctx.beginPath();
            ctx.arc(x - 120, y + 50 + wave, 10, 0, Math.PI * 2);
            ctx.arc(x + 120, y + 50 - wave, 10, 0, Math.PI * 2);
            ctx.fill();

        } else if (this.currentGesture === 'POINT_RIGHT') {
            // Right arm points toward cart / left screen
            ctx.beginPath();
            ctx.moveTo(x + 70, y + 150);
            ctx.lineTo(x + 130, y + 140);
            ctx.moveTo(x - 70, y + 150);
            ctx.lineTo(x - 140, y + 180);
            ctx.stroke();

            // Pointing finger indicator
            ctx.fillStyle = '#FCD34D';
            ctx.beginPath();
            ctx.arc(x - 145, y + 180, 8, 0, Math.PI * 2);
            ctx.fill();

        } else {
            // Natural resting pose
            ctx.beginPath();
            ctx.moveTo(x - 75, y + 150);
            ctx.lineTo(x - 40, y + 210);
            ctx.moveTo(x + 75, y + 150);
            ctx.lineTo(x + 40, y + 210);
            ctx.stroke();
        }
        ctx.restore();
    }

    drawParticles(ctx) {
        ctx.save();
        for (const p of this.particles) {
            ctx.globalAlpha = p.alpha;
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }
}
