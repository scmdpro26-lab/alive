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
        let segIndex = 1;
        if (state && state.current_segment_title) {
            const t = state.current_segment_title;
            if (t.startsWith('1') || t.includes('Chào')) segIndex = 1;
            else if (t.startsWith('2') || t.includes('Cận Cảnh')) segIndex = 2;
            else if (t.startsWith('3') || t.includes('Mặc Thử')) segIndex = 3;
            else if (t.startsWith('4') || t.includes('Chốt Đơn')) segIndex = 4;
        }
        return segIndex;
    },

    // Resolve effective video URL and layout mode
    resolveMedia(state, localVideoBlobs, forceVideoMode = true) {
        const segIndex = this.getSegmentIndex(state);
        const localItem = localVideoBlobs ? localVideoBlobs[`segment_video_${segIndex}`] : null;

        let videoUrl = localItem ? localItem.url : (state ? state.current_segment_video_url : null);
        let layout = localItem ? (localItem.layout || 'FULL_SCREEN') : (state ? (state.current_segment_broll_layout || 'NONE') : 'NONE');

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

        if (!forceVideoMode) {
            layout = 'NONE';
            videoUrl = null;
        }

        return { videoUrl, layout, segIndex };
    },

    /**
     * Apply resolved layout into standard DOM elements:
     * - canvasEl: Canvas element for MC avatar
     * - videoEl: Fullscreen / Main video element
     * - pipContainer: Optional PIP wrapper element
     * - pipVideoEl: Video element inside PIP wrapper
     * - splitTopEl: Optional split-top container (if implemented via container classes)
     */
    apply(elements, state, localVideoBlobs, options = {}) {
        const { canvasEl, videoEl, pipContainer, pipVideoEl, bubbleEl, tagEl } = elements;
        const forceVideoMode = options.forceVideoMode !== undefined ? options.forceVideoMode : true;
        const { videoUrl, layout } = this.resolveMedia(state, localVideoBlobs, forceVideoMode);

        // Safe helper for video source update
        const updateVideoSrc = (vEl, src) => {
            if (!vEl) return;
            if (vEl.dataset.currentSrc !== src) {
                vEl.dataset.currentSrc = src;
                vEl.src = src;
                vEl.currentTime = 0;
                vEl.play().catch(e => console.warn('[LiveLayoutEngine] Autoplay suppressed:', e));
            }
        };

        if (videoUrl && layout === 'FULL_SCREEN') {
            // FULL_SCREEN: 100% Video Dominance
            if (canvasEl) canvasEl.style.setProperty('display', 'none', 'important');
            if (pipContainer) pipContainer.style.setProperty('display', 'none', 'important');
            if (videoEl) {
                videoEl.classList.remove('hidden');
                videoEl.style.setProperty('display', 'block', 'important');
                videoEl.style.setProperty('position', 'absolute', 'important');
                videoEl.style.setProperty('inset', '0', 'important');
                videoEl.style.setProperty('width', '100%', 'important');
                videoEl.style.setProperty('height', '100%', 'important');
                videoEl.style.setProperty('object-fit', 'cover', 'important');
                videoEl.style.setProperty('z-index', '1', 'important');
                updateVideoSrc(videoEl, videoUrl);
            }
            // Bubble behavior on Full Screen: Anchor to bottom safe zone with clear contrast
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', 'auto', 'important');
                bubbleEl.style.setProperty('bottom', '80px', 'important');
                bubbleEl.style.setProperty('z-index', '20', 'important');
            }
        } else if (videoUrl && layout === 'PIP_CORNER') {
            // PIP_CORNER: Canvas full view + Floating video card in safe zone top-right
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
                canvasEl.style.setProperty('z-index', '1', 'important');
            }
            if (videoEl) {
                videoEl.style.setProperty('display', 'none', 'important');
                videoEl.classList.add('hidden');
            }
            if (pipContainer && pipVideoEl) {
                pipContainer.classList.remove('hidden');
                pipContainer.style.setProperty('display', 'block', 'important');
                pipContainer.style.setProperty('z-index', '15', 'important');
                updateVideoSrc(pipVideoEl, videoUrl);
            }
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', '40px', 'important');
                bubbleEl.style.setProperty('bottom', 'auto', 'important');
                bubbleEl.style.setProperty('z-index', '20', 'important');
            }
        } else if (videoUrl && layout === 'SPLIT_VERTICAL') {
            // SPLIT_VERTICAL: Top 50% Video, Bottom 50% Virtual MC Canvas
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
                canvasEl.style.setProperty('position', 'absolute', 'important');
                canvasEl.style.setProperty('bottom', '0', 'important');
                canvasEl.style.setProperty('height', '50%', 'important');
                canvasEl.style.setProperty('width', '100%', 'important');
                canvasEl.style.setProperty('z-index', '2', 'important');
            }
            if (videoEl) {
                videoEl.classList.remove('hidden');
                videoEl.style.setProperty('display', 'block', 'important');
                videoEl.style.setProperty('position', 'absolute', 'important');
                videoEl.style.setProperty('top', '0', 'important');
                videoEl.style.setProperty('height', '50%', 'important');
                videoEl.style.setProperty('width', '100%', 'important');
                videoEl.style.setProperty('object-fit', 'cover', 'important');
                videoEl.style.setProperty('z-index', '1', 'important');
                updateVideoSrc(videoEl, videoUrl);
            }
            if (pipContainer) pipContainer.style.setProperty('display', 'none', 'important');
            if (bubbleEl) {
                bubbleEl.style.setProperty('top', '48%', 'important');
                bubbleEl.style.setProperty('bottom', 'auto', 'important');
                bubbleEl.style.setProperty('z-index', '20', 'important');
            }
        } else {
            // NONE / Fallback: Virtual MC Avatar Only
            if (canvasEl) {
                canvasEl.style.setProperty('display', 'block', 'important');
                canvasEl.style.setProperty('position', 'relative', 'important');
                canvasEl.style.setProperty('width', '100%', 'important');
                canvasEl.style.setProperty('height', '100%', 'important');
                canvasEl.style.setProperty('z-index', '1', 'important');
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
                bubbleEl.style.setProperty('top', '40px', 'important');
                bubbleEl.style.setProperty('bottom', 'auto', 'important');
                bubbleEl.style.setProperty('z-index', '20', 'important');
            }
        }

        // Safe-Zone status pill
        if (tagEl) {
            tagEl.style.setProperty('z-index', '25', 'important');
        }
    }
};

if (typeof window !== 'undefined') {
    window.LiveLayoutEngine = LiveLayoutEngine;
}
