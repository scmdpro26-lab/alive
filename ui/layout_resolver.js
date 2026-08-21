/**
 * SCMD Auto Live - Unified Live Layout Engine (v2.0)
 * Standardized across Dashboard Preview (app.js) and OBS Transparent Overlay (mc-overlay.html).
 * Enforces single source of truth for:
 * 1. Layout resolution (FULL_SCREEN, PIP_CORNER, SPLIT_VERTICAL, NONE).
 * 2. TikTok 9:16 Safe-Zone rules.
 * 3. Z-Index hierarchy & Smart Subtitle positioning.
 */

const LiveLayoutEngine = {
    // Determine active segment index (1..4)
    getSegmentIndex(state) {
        if (state && state.current_segment_index) {
            return Number(state.current_segment_index);
        }
        let segIndex = 1;
        if (state && state.current_segment_title) {
            const t = state.current_segment_title;
            if (t.startsWith('1') || t.includes('Chào') || t.includes('Hook')) segIndex = 1;
            else if (t.startsWith('2') || t.includes('Cận Cảnh') || t.includes('B-Roll') || t.includes('Soi')) segIndex = 2;
            else if (t.startsWith('3') || t.includes('Mặc Thử') || t.includes('Người Mẫu') || t.includes('Trải Nghiệm')) segIndex = 3;
            else if (t.startsWith('4') || t.includes('Chốt Đơn') || t.includes('Kêu Gọi') || t.includes('CTA')) segIndex = 4;
        }
        return segIndex;
    },

    // Resolve effective video URL and layout mode
    resolveMedia(state, localVideoBlobs, forceVideoMode = true) {
        const segIndex = this.getSegmentIndex(state);
        let localItem = null;
        if (localVideoBlobs) {
            localItem = localVideoBlobs[segIndex] || 
                        localVideoBlobs[`segment_video_${segIndex}`] || 
                        localVideoBlobs[String(segIndex)] || 
                        (state?.current_product_id ? localVideoBlobs[`video_${state.current_product_id}_seg_${segIndex}`] : null) || 
                        (state?.pinned_product?.product_id ? localVideoBlobs[`video_${state.pinned_product.product_id}_seg_${segIndex}`] : null) ||
                        null;
        }

        let videoUrl = localItem ? localItem.url : (state ? (state.current_segment_video_url || null) : null);
        let layout = localItem ? (localItem.layout || 'FULL_SCREEN') : (state ? (state.current_segment_broll_layout || 'FULL_SCREEN') : 'FULL_SCREEN');

        // Fallback: If no video is explicitly bound, auto-fallback to Real Human Host Videos
        if (!videoUrl && forceVideoMode) {
            const defaultMap = {
                1: '/assets/videos/video1.mp4',
                2: '/assets/videos/1.mp4',
                3: '/assets/videos/2.mp4',
                4: '/assets/videos/3.mp4'
            };
            videoUrl = defaultMap[segIndex] || '/assets/videos/video1.mp4';
            layout = 'FULL_SCREEN';
        }

        if (layout === 'NONE' && forceVideoMode) {
            layout = 'FULL_SCREEN';
        }

        return { videoUrl, layout, segIndex };
    },

    /**
     * Apply resolved layout into standard DOM elements:
     * - canvasEl: Canvas element for MC avatar
     * - videoEl: Video element for clean live footage
     * - pipContainer: Picture-in-picture floating frame
     * - bubbleEl: MC speech bubble
     */
    apply(elements, state, localVideoBlobs, options = {}) {
        const { canvasEl, videoEl, pipContainer, pipVideoEl, bubbleEl, tagEl } = elements;
        const forceVideoMode = options.forceVideoMode !== undefined ? options.forceVideoMode : true;
        const { videoUrl, layout } = this.resolveMedia(state, localVideoBlobs, forceVideoMode);

        // Safe helper for video source update with Audio Preemption & Ducking
        const updateVideoSrc = (vEl, src) => {
            if (!vEl) return;
            const isInsideIframe = (typeof window !== 'undefined') && (
                (window.self !== window.top) || 
                (new URLSearchParams(window.location.search).get('preview') === '1') ||
                (new URLSearchParams(window.location.search).get('iframe') === '1')
            );

            if (vEl.dataset.currentSrc !== src) {
                vEl.dataset.currentSrc = src;
                vEl.src = src;
                vEl.currentTime = 0;

                if (isInsideIframe) {
                    vEl.muted = true;
                    vEl.volume = 0.0;
                } else {
                    vEl.muted = false;
                    vEl.volume = (typeof window !== 'undefined' && window.isMCSpeaking) ? 0.05 : 0.20;
                }

                vEl.load();
                vEl.play().catch(e => {
                    if (e.name !== 'AbortError' && e.name !== 'NotAllowedError') {
                        console.warn('[LiveLayoutEngine] Play warning:', e);
                    }
                });
            } else {
                // If video already playing, keep volume synchronized with speech ducking
                if (isInsideIframe) {
                    vEl.muted = true;
                    vEl.volume = 0.0;
                } else {
                    if (!vEl.muted) {
                        vEl.volume = (typeof window !== 'undefined' && window.isMCSpeaking) ? 0.05 : 0.20;
                    }
                }
            }
        };

        const mcWrapper = elements.mcWrapper || (canvasEl ? canvasEl.parentElement : null);

        // Apply MC Floating Position & Roaming within TikTok Safe-Zone (Y: 350px - 680px)
        const mcPos = state?.mc_position || 'BOTTOM_RIGHT';
        const mcFloat = state?.mc_floating_mode || 'AUTO_ROAM';
        
        let effectivePosClass = 'pos-mid-right pos-bottom-right';
        if (mcFloat === 'AUTO_ROAM') {
            const segIndex = this.getSegmentIndex(state);
            // Non-intrusive safe-zone positioning based on active segment
            if (segIndex === 3) effectivePosClass = 'pos-mid-left pos-bottom-left';
            else effectivePosClass = 'pos-mid-right pos-bottom-right';
        } else {
            if (mcPos === 'BOTTOM_LEFT' || mcPos === 'MID_LEFT') effectivePosClass = 'pos-mid-left pos-bottom-left';
            else if (mcPos === 'PIP_TOP_RIGHT') effectivePosClass = 'pos-pip-top-right';
            else if (mcPos === 'CENTER' || mcPos === 'MID_CENTER') effectivePosClass = 'pos-mid-center pos-center';
            else effectivePosClass = 'pos-mid-right pos-bottom-right';
        }

        if (mcWrapper) {
            mcWrapper.className = `layer-mascot mc-floating-wrapper ${effectivePosClass} floating-hover`;
            mcWrapper.style.setProperty('z-index', '30', 'important');
        }

        if (videoUrl && (layout === 'FULL_SCREEN' || layout === 'FLOATING_MC')) {
            // LAYER 1: Fullscreen Video Background (z-index: 10) + LAYER 3: MC (z-index: 30)
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
            }
            if (pipContainer) pipContainer.style.setProperty('display', 'none', 'important');
            if (videoEl) {
                videoEl.classList.remove('hidden');
                videoEl.style.setProperty('display', 'block', 'important');
                videoEl.style.setProperty('position', 'absolute', 'important');
                videoEl.style.setProperty('inset', '0', 'important');
                videoEl.style.setProperty('width', '100%', 'important');
                videoEl.style.setProperty('height', '100%', 'important');
                videoEl.style.setProperty('object-fit', 'cover', 'important');
                videoEl.style.setProperty('z-index', '10', 'important');
                updateVideoSrc(videoEl, videoUrl);
            }
            // Bubble behavior on Full Screen: Anchor to bottom safe zone with clear contrast
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', 'auto', 'important');
                bubbleEl.style.setProperty('bottom', '40px', 'important');
                bubbleEl.style.setProperty('z-index', '42', 'important');
            }
        } else if (videoUrl && layout === 'PIP_CORNER') {
            // PIP_CORNER: Canvas view + Floating PIP Video in Safe-Zone Top-Right
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
            }
            if (videoEl) {
                videoEl.style.setProperty('display', 'none', 'important');
                videoEl.classList.add('hidden');
            }
            if (pipContainer && pipVideoEl) {
                pipContainer.classList.remove('hidden');
                pipContainer.style.setProperty('display', 'block', 'important');
                pipContainer.style.setProperty('top', '140px', 'important');
                pipContainer.style.setProperty('right', '16px', 'important');
                pipContainer.style.setProperty('z-index', '35', 'important');
                updateVideoSrc(pipVideoEl, videoUrl);
            }
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', 'auto', 'important');
                bubbleEl.style.setProperty('bottom', '40px', 'important');
                bubbleEl.style.setProperty('z-index', '42', 'important');
            }
        } else if (videoUrl && layout === 'SPLIT_VERTICAL') {
            // SPLIT_VERTICAL: Top 50% Video (z-index: 10), Bottom 50% Virtual MC (z-index: 30)
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
                canvasEl.style.setProperty('position', 'absolute', 'important');
                canvasEl.style.setProperty('bottom', '0', 'important');
                canvasEl.style.setProperty('height', '50%', 'important');
                canvasEl.style.setProperty('width', '100%', 'important');
                canvasEl.style.setProperty('z-index', '30', 'important');
            }
            if (videoEl) {
                videoEl.classList.remove('hidden');
                videoEl.style.setProperty('display', 'block', 'important');
                videoEl.style.setProperty('position', 'absolute', 'important');
                videoEl.style.setProperty('top', '0', 'important');
                videoEl.style.setProperty('height', '50%', 'important');
                videoEl.style.setProperty('width', '100%', 'important');
                videoEl.style.setProperty('object-fit', 'cover', 'important');
                videoEl.style.setProperty('z-index', '10', 'important');
                updateVideoSrc(videoEl, videoUrl);
            }
            if (pipContainer) pipContainer.style.setProperty('display', 'none', 'important');
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', '48%', 'important');
                bubbleEl.style.setProperty('bottom', 'auto', 'important');
                bubbleEl.style.setProperty('z-index', '42', 'important');
            }
        } else {
            // NONE / Fallback: Virtual MC Avatar Only (z-index: 30)
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
                canvasEl.style.setProperty('position', 'relative', 'important');
                canvasEl.style.setProperty('width', '100%', 'important');
                canvasEl.style.setProperty('height', '100%', 'important');
                canvasEl.style.setProperty('z-index', '30', 'important');
            }
            if (videoEl) {
                videoEl.style.setProperty('display', 'none', 'important');
                videoEl.classList.add('hidden');
            }
            if (pipContainer) {
                pipContainer.style.setProperty('display', 'none', 'important');
                pipContainer.classList.add('hidden');
            }
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', 'auto', 'important');
                bubbleEl.style.setProperty('bottom', '40px', 'important');
                bubbleEl.style.setProperty('z-index', '42', 'important');
            }
        }

        // Safe-Zone status pill
        if (tagEl) {
            tagEl.style.setProperty('z-index', '45', 'important');
        }
    }
};

if (typeof window !== 'undefined') {
    window.LiveLayoutEngine = LiveLayoutEngine;
}
