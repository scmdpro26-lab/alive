# SCMD Auto Live - 04 Frontend Studio & OBS 9:16 Overlay

> **Description:** Giao diện Studio điều khiển, MC 3D Canvas Renderer (Bay lượn & Nhào lộn 360), Audio Engine, và Layout Resolver.
> **Total Files:** 12
> **Generated For:** Google NotebookLM AI Knowledge Base

## 📑 Mục Lục Các File (Table of Files):
- `ui/app.js`
- `ui/chroma_avatar.js`
- `ui/index.html`
- `ui/layout_resolver.js`
- `ui/mc-overlay.html`
- `ui/mc_renderer.js`
- `ui/mc_speech.js`
- `ui/studio.html`
- `ui/studio.js`
- `ui/style.css`
- `ui/test_speech.mp3`
- `ui/video_store.js`


======================================================================
### FILE: `ui/app.js` (1377 lines)
======================================================================

```javascript
/**
 * SCMD Auto Live Pro v4.1 - Live Commerce Control Center Client Logic (Pro Edition)
 */

function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function showToast(message, type = 'info') {
    let toastContainer = document.getElementById('scmdToastContainer');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'scmdToastContainer';
        toastContainer.className = 'fixed bottom-6 right-6 z-50 flex flex-col gap-2.5 max-w-sm pointer-events-none';
        document.body.appendChild(toastContainer);
    }
    const toast = document.createElement('div');
    const isError = type === 'error' || type === 'danger';
    const isWarn = type === 'warn' || type === 'warning';
    const bgClass = isError ? 'bg-red-950/90 border-red-500/50 text-red-200' :
                    isWarn ? 'bg-amber-950/90 border-amber-500/50 text-amber-200' :
                    'bg-dark-900/95 border-brand-500/50 text-slate-100';
    const icon = isError ? 'fa-circle-xmark text-red-400' :
                 isWarn ? 'fa-triangle-exclamation text-amber-400' :
                 'fa-circle-check text-brand-400';
    toast.className = `p-3 rounded-xl border backdrop-blur-md shadow-2xl flex items-center gap-3 text-xs font-semibold pointer-events-auto transition-all duration-300 transform translate-y-2 opacity-0 ${bgClass}`;
    toast.innerHTML = `
        <i class="fa-solid ${icon} text-sm flex-shrink-0"></i>
        <span class="flex-1">${escapeHtml(message)}</span>
    `;
    toastContainer.appendChild(toast);
    requestAnimationFrame(() => {
        toast.classList.remove('translate-y-2', 'opacity-0');
        toast.classList.add('translate-y-0', 'opacity-100');
    });
    setTimeout(() => {
        toast.classList.add('opacity-0', 'translate-y-2');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// [BẢO MẬT] URL Token Sanitizer & Runtime Authentication Preservation
function initAuthSecurity() {
    try {
        const urlParams = new URLSearchParams(window.location.search);
        const token = urlParams.get('token');
        if (token) {
            window.__SCMD_AUTH_TOKEN__ = token;
            try { sessionStorage.setItem('__SCMD_AUTH_TOKEN__', token); } catch(e) {}
            urlParams.delete('token');
            const cleanQuery = urlParams.toString() ? '?' + urlParams.toString() : '';
            const cleanUrl = window.location.pathname + cleanQuery + window.location.hash;
            window.history.replaceState(null, '', cleanUrl);
        } else {
            try {
                const saved = sessionStorage.getItem('__SCMD_AUTH_TOKEN__');
                if (saved) window.__SCMD_AUTH_TOKEN__ = saved;
            } catch(e) {}
        }
    } catch(e) {}
}
initAuthSecurity();

// [BẢO MẬT] Tự động đính kèm X-SCMD-Token vào mọi request nếu có
const _originalFetch = window.fetch;
window.fetch = function (url, options = {}) {
    options = options || {};
    const token = window.__SCMD_AUTH_TOKEN__ || (new URLSearchParams(window.location.search)).get('token');
    if (token) {
        if (options.headers instanceof Headers) {
            if (!options.headers.has('X-SCMD-Token')) {
                options.headers.set('X-SCMD-Token', token);
            }
        } else {
            options.headers = Object.assign({}, options.headers, { 'X-SCMD-Token': token });
        }
    }
    return _originalFetch(url, options);
};

let currentOperatingMode = 'AUTONOMOUS';
let lastLiveSpokenScript = '';

const POLL_INTERVALS = {
    VISIBLE_ACTIVE: 1000,
    VISIBLE_IDLE: 2500,
    HIDDEN_ACTIVE: 5000,
    HIDDEN_IDLE: 15000
};
let isPollInflight = false;
let pollTimer = null;
let lastKnownLiveActive = false;

function getAdaptivePollInterval() {
    const isVisible = (document.visibilityState === 'visible');
    if (isVisible) {
        return lastKnownLiveActive ? POLL_INTERVALS.VISIBLE_ACTIVE : POLL_INTERVALS.VISIBLE_IDLE;
    } else {
        return lastKnownLiveActive ? POLL_INTERVALS.HIDDEN_ACTIVE : POLL_INTERVALS.HIDDEN_IDLE;
    }
}

function scheduleNextPoll(delayMs = null) {
    if (pollTimer) clearTimeout(pollTimer);
    const delay = delayMs !== null ? delayMs : getAdaptivePollInterval();
    pollTimer = setTimeout(pollState, delay);
}

window.addEventListener('DOMContentLoaded', () => {
    startLiveClock();
    pollState();
    checkLiveStartedWorkflow();
});

document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') {
        pollState();
    } else {
        scheduleNextPoll();
    }
});

let liveSeconds = 0;

function startLiveClock() {
    setInterval(() => {
        liveSeconds++;
        const hrs = String(Math.floor(liveSeconds / 3600)).padStart(2, '0');
        const mins = String(Math.floor((liveSeconds % 3600) / 60)).padStart(2, '0');
        const secs = String(liveSeconds % 60).padStart(2, '0');
        const timerEl = document.getElementById('liveTimerText');
        if (timerEl) timerEl.innerText = `${hrs}:${mins}:${secs}`;
    }, 1000);
}

async function pollState() {
    if (isPollInflight) return;
    isPollInflight = true;
    try {
        const res = await fetch('/api/state');
        if (res.ok) {
            const data = await res.json();
            lastKnownLiveActive = (data.live_status === 'LIVE' || data.is_running === true);
            renderShowState(data);
        }
        pollTikTokStatus();
    } catch (e) {
        console.warn('[Dashboard] State polling error:', e);
    } finally {
        isPollInflight = false;
        scheduleNextPoll();
    }
}

function renderShowState(state) {
    // 0. Synchronize Studio Config & Voice
    try {
        const raw = localStorage.getItem('scmd_studio_custom_config');
        if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed.layer3?.voiceId && typeof LiveSpeechEngine !== 'undefined') {
                LiveSpeechEngine.setVoice(parsed.layer3.voiceId);
            }
        }
    } catch(e) {}

    // 1. Operating Mode & Telemetry
    if (state.operating_mode) {
        updateOperatingModeUI(state.operating_mode);
    }
    const teleBadge = document.getElementById('telemetryStatusBadge');
    const txtFrameStatus = document.getElementById('txtFrameStatus');
    if (state.visual_verified) {
        if (teleBadge) {
            teleBadge.className = 'flex items-center gap-1 text-emerald-400 font-semibold';
            teleBadge.innerHTML = '<i class="fa-solid fa-shield-halved"></i> OUTPUT VERIFIED (OBS 9:16)';
        }
        if (txtFrameStatus) txtFrameStatus.innerText = 'ACK RENDERED (OK)';
    } else {
        if (teleBadge) {
            teleBadge.className = 'flex items-center gap-1 text-amber-400 font-semibold';
            teleBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> SYNCING OVERLAY...';
        }
        if (txtFrameStatus) txtFrameStatus.innerText = 'WAITING ACK';
    }

    // 2. Active Pinned Product
    const p = state.pinned_product || (state.product_queue && state.product_queue[0]);
    if (p) {
        document.getElementById('activeProdName').innerText = p.name || 'Sản phẩm';
        document.getElementById('activeProdPrice').innerText = `${(p.price_vnd || p.price || 0).toLocaleString('vi-VN')}đ`;
        document.getElementById('activeProdBasePrice').innerText = `${(p.base_price_vnd || 0).toLocaleString('vi-VN')}đ`;
        document.getElementById('activeProdStock').innerText = p.stock ?? 0;
        document.getElementById('activeProdFloorPrice').innerText = `${(p.floor_price_vnd || 150000).toLocaleString('vi-VN')}đ`;
        if (p.thumbnail_url) {
            document.getElementById('activeProdImg').src = p.thumbnail_url;
        }
        const flashBadge = document.getElementById('badgeFlashSale');
        if (flashBadge) {
            flashBadge.innerText = p.discount_percent > 0 ? `⚡ FLASH SALE -${p.discount_percent}%` : '🔥 ĐANG GHIM';
        }
    }

    // 3. Product Queue List
    const queue = state.product_queue || [];
    const countEl = document.getElementById('txtQueueCount');
    if (countEl) countEl.innerText = `${queue.length} sản phẩm`;

    const container = document.getElementById('productQueueContainer');
    if (container && queue.length > 0) {
        container.innerHTML = queue.map((item, idx) => `
            <div class="p-3 rounded-xl bg-dark-950 border ${item.is_pinned ? 'border-red-500/60 shadow-md shadow-red-500/10' : 'border-dark-800'} flex items-center justify-between gap-3 transition">
                <div class="flex items-center gap-3 min-w-0">
                    <span class="w-6 h-6 rounded-lg ${item.is_pinned ? 'bg-red-500 text-white' : 'bg-dark-800 text-slate-400'} font-black text-xs flex items-center justify-center flex-shrink-0">
                        ${idx + 1}
                    </span>
                    <div class="flex flex-col min-w-0">
                        <span class="text-xs font-bold text-white truncate">${escapeHtml(item.name)}</span>
                        <div class="flex items-center gap-2 text-[11px] text-slate-400 font-mono">
                            <span class="text-brand-400 font-bold">${(item.price_vnd || 0).toLocaleString('vi-VN')}đ</span>
                            <span>•</span>
                            <span>Kho: <strong class="text-slate-200">${item.stock}</strong></span>
                        </div>
                    </div>
                </div>
                <div class="flex items-center gap-1.5 flex-shrink-0">
                    ${!item.is_pinned ? `
                        <button onclick="triggerPinProduct('${escapeHtml(item.product_id)}', this)" class="px-2.5 py-1 bg-red-600/20 hover:bg-red-600/30 text-red-300 border border-red-500/30 rounded-lg text-[11px] font-bold transition">
                            <i class="fa-solid fa-thumbtack"></i> Ghim
                        </button>
                    ` : `
                        <span class="px-2 py-0.5 bg-red-500/20 text-red-400 border border-red-500/30 rounded text-[10px] font-extrabold">
                            ĐANG GHIM
                        </span>
                    `}
                    <button onclick="triggerActivateProduct('${escapeHtml(item.product_id)}', this)" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-750 text-slate-300 border border-dark-700 rounded-lg text-[11px] font-bold transition">
                        Tâm Điểm
                    </button>
                </div>
            </div>
        `).join('');
    }

    // 4. KPI Funnel (display real numbers, default 0 instead of fake vanity numbers)
    const funnel = state.funnel_metrics || {};
    if (document.getElementById('kpiImpressions')) document.getElementById('kpiImpressions').innerText = funnel.impressions !== undefined ? funnel.impressions : 0;
    if (document.getElementById('kpiCartOpens')) document.getElementById('kpiCartOpens').innerText = funnel.derived_cart_opens !== undefined ? funnel.derived_cart_opens : 0;
    if (document.getElementById('kpiOrdersPaid')) document.getElementById('kpiOrdersPaid').innerText = funnel.orders_paid !== undefined ? funnel.orders_paid : 0;
    if (document.getElementById('kpiRevenue')) document.getElementById('kpiRevenue').innerText = `${(funnel.revenue_vnd !== undefined ? funnel.revenue_vnd : 0).toLocaleString('vi-VN')}đ`;

    // Dynamic Version Sync
    if (state.version && document.getElementById('appVersionBadge')) {
        document.getElementById('appVersionBadge').innerText = 'v' + state.version;
    }

    // 5. Segment Script Subtitle Sync (Pure visual text, NO auto TTS speech)
    if (state.current_segment_script && state.current_segment_script !== lastLiveSpokenScript) {
        lastLiveSpokenScript = state.current_segment_script;
        appendChatLog('📝 Kịch Bản Đoạn', state.current_segment_script);
    }

    // 6. "Bà Nội Cũng Hiểu" Status Widget (BT6)
    _updateStatusWidget(state);

    // 7. Update MC Position UI
    _updateMCPositionUI(state);
}

function _updateMCPositionUI(state) {
    const posTxt = document.getElementById('txtMCPos');
    const floatMode = state.mc_floating_mode || 'AUTO_ROAM';
    const pos = state.mc_position || 'BOTTOM_RIGHT';

    if (posTxt) {
        if (floatMode === 'AUTO_ROAM') {
            posTxt.innerText = 'Tự Động Bay (Auto-Roam)';
            posTxt.className = 'text-purple-400 font-bold';
        } else {
            const map = {
                'BOTTOM_RIGHT': 'Góc Phải Dưới',
                'BOTTOM_LEFT': 'Góc Trái Dưới',
                'PIP_TOP_RIGHT': 'Thu Nhỏ PIP',
                'CENTER': 'Chính Giữa'
            };
            posTxt.innerText = map[pos] || pos;
            posTxt.className = 'text-sky-400 font-bold';
        }
    }

    // Highlight active button
    const btnAuto = document.getElementById('btnPosAuto');
    const btnBR = document.getElementById('btnPosBR');
    const btnBL = document.getElementById('btnPosBL');
    const btnPIP = document.getElementById('btnPosPIP');

    const defaultBtnClass = 'py-1.5 px-2 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-300 font-bold text-[11px] flex items-center justify-center gap-1 transition';
    const activeBtnClass = 'py-1.5 px-2 rounded-lg bg-purple-600/40 border border-purple-500/80 text-purple-200 font-bold text-[11px] flex items-center justify-center gap-1 transition shadow-sm';

    if (btnAuto) btnAuto.className = floatMode === 'AUTO_ROAM' ? activeBtnClass : defaultBtnClass;
    if (btnBR) btnBR.className = (floatMode === 'FIXED' && pos === 'BOTTOM_RIGHT') ? activeBtnClass : defaultBtnClass;
    if (btnBL) btnBL.className = (floatMode === 'FIXED' && pos === 'BOTTOM_LEFT') ? activeBtnClass : defaultBtnClass;
    if (btnPIP) btnPIP.className = (floatMode === 'FIXED' && pos === 'PIP_TOP_RIGHT') ? activeBtnClass : defaultBtnClass;
}

/**
 * Updates the plain-language status widget on the Hero Launch Zone.
 * Uses only everyday Vietnamese — no tech jargon exposed.
 */
function _updateStatusWidget(state) {
    const dot   = document.getElementById('statusDot');
    const label = document.getElementById('statusLabel');
    const pName = document.getElementById('statusProdName');
    const stock = document.getElementById('statusStock');
    if (!dot || !label) return;

    const liveStatus = (state.live_status || '').toUpperCase();
    const isLive = liveStatus === 'LIVE' || liveStatus === 'RUNNING';
    const isPaused = liveStatus === 'PAUSED' || liveStatus === 'DEGRADED';

    if (isLive) {
        dot.className = 'w-2.5 h-2.5 rounded-full bg-emerald-500 flex-shrink-0 animate-pulse-live';
        label.textContent = '🟢 Đang Treo Live Bán Hàng Tự Động';
        label.className = 'text-xs font-extrabold text-emerald-400 tracking-wide uppercase';
    } else if (isPaused) {
        dot.className = 'w-2.5 h-2.5 rounded-full bg-amber-400 flex-shrink-0';
        label.textContent = '🟡 Tạm Dừng — Chưa Phát Sóng';
        label.className = 'text-xs font-extrabold text-amber-400 tracking-wide uppercase';
    } else {
        dot.className = 'w-2.5 h-2.5 rounded-full bg-slate-600 flex-shrink-0';
        label.textContent = 'Chưa Bắt Đầu';
        label.className = 'text-xs font-extrabold text-slate-400 tracking-wide uppercase';
    }

    // Product name
    const prodName = state.product_name || (state.pinned_product && state.pinned_product.name) || '';
    if (pName) pName.textContent = prodName || '—';

    // Stock
    const stockVal = state.stock ?? (state.pinned_product && state.pinned_product.stock);
    if (stock) {
        if (stockVal != null) {
            stock.textContent = `${stockVal} chiếc`;
            stock.className = stockVal <= 5
                ? 'text-[11px] font-bold text-red-400'
                : 'text-[11px] font-bold text-brand-400';
        } else {
            stock.textContent = '—';
        }
    }

    // Automation widgets sync
    _updateAutomationWidget(state);
}

function _updateAutomationWidget(state) {
    if (state.flash_timer_enabled !== undefined) {
        isFlashTimerActive = Boolean(state.flash_timer_enabled);
        const ftIcon = document.getElementById('flashTimerIcon');
        const ftLabel = document.getElementById('flashTimerLabel');
        const btnFt = document.getElementById('btnFlashTimer');
        if (ftLabel && ftIcon) {
            ftLabel.textContent = `Flash Timer: ${state.flash_timer_enabled ? 'Bật' : 'Tắt'}`;
            ftIcon.textContent = state.flash_timer_enabled ? '⏰' : '⏸️';
        }
        if (btnFt) {
            btnFt.className = state.flash_timer_enabled
                ? 'py-2 px-3 bg-amber-500/15 border border-amber-500/30 text-amber-300 rounded-xl text-xs font-bold flex items-center gap-2 transition'
                : 'py-2 px-3 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-400 rounded-xl text-xs font-bold flex items-center gap-2 transition';
        }
    }

    if (state.sequencer_enabled !== undefined) {
        isSequencerActive = Boolean(state.sequencer_enabled);
        const seqIcon = document.getElementById('sequencerIcon');
        const seqLabel = document.getElementById('sequencerLabel');
        const btnSeq = document.getElementById('btnSequencer');
        if (seqLabel && seqIcon) {
            seqLabel.textContent = `Xả Kho: ${state.sequencer_enabled ? 'Bật' : 'Tắt'}`;
            seqIcon.textContent = state.sequencer_enabled ? '🔄' : '⏸️';
        }
        if (btnSeq) {
            btnSeq.className = state.sequencer_enabled
                ? 'py-2 px-3 bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 rounded-xl text-xs font-bold flex items-center gap-2 transition'
                : 'py-2 px-3 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-400 rounded-xl text-xs font-bold flex items-center gap-2 transition';
        }
    }
}

function updateOperatingModeUI(mode) {

    currentOperatingMode = mode;
    const btnManual = document.getElementById('btnModeManual');
    const btnAssisted = document.getElementById('btnModeAssisted');
    const btnAuto = document.getElementById('btnModeAutonomous');

    [btnManual, btnAssisted, btnAuto].forEach(b => {
        if (b) b.className = 'px-3 py-1 text-xs font-bold rounded-lg text-slate-400 hover:text-white transition';
    });

    if (mode === 'MANUAL' && btnManual) {
        btnManual.className = 'px-3 py-1 text-xs font-bold rounded-lg bg-amber-500 text-dark-950 shadow-sm transition';
    } else if (mode === 'ASSISTED' && btnAssisted) {
        btnAssisted.className = 'px-3 py-1 text-xs font-bold rounded-lg bg-sky-500 text-dark-950 shadow-sm transition';
    } else if (mode === 'AUTONOMOUS' && btnAuto) {
        btnAuto.className = 'px-3 py-1 text-xs font-bold rounded-lg bg-brand-500 text-dark-950 shadow-sm transition';
    }
}

// =========================================================
// 1-CHẠM BẮT ĐẦU LIVE & PRE-FLIGHT CHECKLIST (CẢI TIẾN 1)
async function triggerMasterOneClickLive() {
    // 1-Click streamlined flow: Direct to Studio Setup
    window.location.href = '/studio.html';
}

function checkLiveStartedWorkflow() {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('live_started') === '1') {
        // Safe unlock and start audio
        if (typeof LiveSpeechEngine !== 'undefined') {
            try {
                if (typeof LiveSpeechEngine.unmute === 'function') {
                    LiveSpeechEngine.unmute();
                }
            } catch (e) {}
            try {
                if (typeof LiveSpeechEngine.toggleBackgroundMusic === 'function' && !LiveSpeechEngine.bgMusicEnabled) {
                    LiveSpeechEngine.toggleBackgroundMusic();
                }
            } catch (e) {}
            try {
                if (typeof LiveSpeechEngine.speak === 'function') {
                    LiveSpeechEngine.speak("Hệ thống S-Live đã kết nối OBS thành công! Kính mời quý khách kết nối TikTok Live Studio để phát sóng!", { interrupt: true });
                }
            } catch (e) {}
        }
        openTikTokConnectModal();
    }
}

function openTikTokConnectModal() {
    const modal = document.getElementById('tiktokConnectModal');
    if (modal) modal.classList.remove('hidden');
}

function closeTikTokConnectModal() {
    const modal = document.getElementById('tiktokConnectModal');
    if (modal) modal.classList.add('hidden');
    // Clean URL query param without reload
    const cleanUrl = window.location.protocol + "//" + window.location.host + window.location.pathname;
    window.history.replaceState({path: cleanUrl}, '', cleanUrl);
}

function copyOverlayUrl() {
    const url = `${window.location.protocol}//${window.location.host}/mc-overlay.html`;
    navigator.clipboard.writeText(url).then(() => {
        const btn = document.getElementById('btnCopyOverlayUrl');
        if (btn) {
            btn.innerHTML = '<i class="fa-solid fa-check text-emerald-400"></i> Đã Copy Link!';
            setTimeout(() => {
                btn.innerHTML = '<i class="fa-solid fa-copy"></i> Copy Link Overlay';
            }, 2000);
        }
    });
}

async function runPreflightCheck() {
    const spinner = document.getElementById('preflightSpinner');
    const doneIcon = document.getElementById('preflightDoneIcon');
    const list = document.getElementById('preflightList');
    const msg = document.getElementById('preflightMessage');
    const btnProceed = document.getElementById('preflightProceedBtn');

    try {
        const res = await fetch('/api/preflight/check');
        const data = await res.json();

        if (spinner) spinner.classList.add('hidden');
        if (doneIcon) doneIcon.classList.remove('hidden');

        if (list && data.checks) {
            list.innerHTML = data.checks.map(c => `
                <li class="flex items-start gap-2 text-xs font-semibold ${c.ok ? 'text-emerald-400' : 'text-amber-400'}">
                    <span class="text-sm shrink-0">${c.ok ? '✅' : '⚠️'}</span>
                    <div class="flex flex-col">
                        <span>${c.label}</span>
                        ${c.hint ? `<span class="text-[10px] text-slate-400 font-normal mt-0.5">${c.hint}</span>` : ''}
                    </div>
                </li>
            `).join('');
        }

        if (msg) {
            msg.textContent = data.message || (data.all_clear ? 'Hệ thống đã sẵn sàng!' : 'Có một số cảnh báo cần lưu ý.');
            msg.className = `text-xs text-center font-medium ${data.all_clear ? 'text-emerald-400' : 'text-amber-300'}`;
        }

        // Show proceed button
        if (btnProceed) {
            btnProceed.classList.remove('hidden');
            btnProceed.textContent = data.all_clear ? '🚀 Bắt Đầu Live Ngay!' : '▶️ Vẫn Tiếp Tục Bắt Đầu';
        }
    } catch (e) {
        if (spinner) spinner.classList.add('hidden');
        if (msg) {
            msg.textContent = 'Không thể kết nối máy chủ để kiểm tra. Vẫn có thể thử bắt đầu live.';
            msg.className = 'text-xs text-center text-amber-400 font-medium';
        }
        if (btnProceed) {
            btnProceed.classList.remove('hidden');
            btnProceed.textContent = '▶️ Tiếp Tục Live';
        }
    }
}

async function proceedAfterPreflight() {
    closePreflightModal();

    // 1. Unlock and enable Audio
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.unmute();
        LiveSpeechEngine.playOrderCelebration();
        if (!LiveSpeechEngine.bgMusicEnabled) {
            LiveSpeechEngine.toggleBackgroundMusic();
            const btnBg = document.getElementById('btnBgMusic');
            if (btnBg) btnBg.innerHTML = '<i class="fa-solid fa-pause text-xs text-purple-400"></i> <span>Tắt Nhạc Nền</span>';
        }
        const btnAud = document.getElementById('btnAudioToggle');
        if (btnAud) btnAud.innerHTML = '<i class="fa-solid fa-volume-high text-xs text-emerald-400"></i> <span>Tắt Âm Thanh</span>';
        LiveSpeechEngine.speak("Chào mừng quý khách đến với phiên livestream bán hàng tự động của shop!", { interrupt: true });
    }

    // 2. Trigger OBS Auto Setup
    try {
        await fetch('/api/obs/auto_setup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
    } catch (e) {}

    appendChatLog('🚀 SCMD Live', 'ĐÃ BẬT PHIÊN LIVE BÁN HÀNG 1-CHẠM THÀNH CÔNG! OBS 9:16 và âm thanh AI đã sẵn sàng.');
    pollState();
}

// =========================================================
// AUTOMATION ACTION HANDLERS (CẢI TIẾN 2 & 5)
// =========================================================

let isFlashTimerActive = true;
async function toggleFlashTimer() {
    isFlashTimerActive = !isFlashTimerActive;
    try {
        const res = await fetch('/api/timeline/flash_timer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ enabled: isFlashTimerActive, interval_s: 360.0 })
        });
        const data = await res.json();
        appendChatLog('⏰ Flash Timer', data.message || `Flash Sale Timer: ${isFlashTimerActive ? 'BẬT' : 'TẮT'}`);
        pollState();
    } catch (e) {
        appendChatLog('⚠️ Lỗi Flash Timer', 'Không thể cấu hình timer: ' + e);
    }
}

let isSequencerActive = false;
async function toggleSequencer() {
    isSequencerActive = !isSequencerActive;
    try {
        const res = await fetch('/api/sequencer/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ enabled: isSequencerActive, interval_s: 480.0 })
        });
        const data = await res.json();
        if (data.status === 'warning') {
            isSequencerActive = false;
            showToast(data.message, 'warn');
        }
        appendChatLog('🔄 Xả Kho Tự Động', data.message || `Xả Kho: ${isSequencerActive ? 'BẬT' : 'TẮT'}`);
        pollState();
    } catch (e) {
        appendChatLog('⚠️ Lỗi Xả Kho', 'Không thể bật/tắt Xả Kho: ' + e);
    }
}

async function forceRotateProduct() {
    try {
        const res = await fetch('/api/sequencer/rotate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        appendChatLog('⏭️ Chuyển Sản Phẩm', data.message || 'Đã gửi lệnh chuyển sản phẩm.');
        if (data.status === 'success' && typeof LiveSpeechEngine !== 'undefined') {
            LiveSpeechEngine.playDealAlert();
        }
        pollState();
    } catch (e) {
        appendChatLog('⚠️ Lỗi Chuyển Sản Phẩm', 'Không thể chuyển: ' + e);
    }
}

function toggleMusic() {
    if (typeof LiveSpeechEngine !== 'undefined' && typeof LiveSpeechEngine.toggleBackgroundMusic === 'function') {
        try {
            const active = LiveSpeechEngine.toggleBackgroundMusic();
            const btn = document.getElementById('btnBgMusic');
            if (btn) {
                btn.innerHTML = active 
                    ? '<i class="fa-solid fa-pause text-xs text-purple-400"></i> <span>Tắt Nhạc Nền</span>'
                    : '<i class="fa-solid fa-play text-xs"></i> <span>Bật Nhạc Nền</span>';
            }
        } catch (e) {
            console.warn('[Live] toggleMusic warning:', e);
        }
    }
}

function toggleAudioSpeech() {
    if (typeof LiveSpeechEngine !== 'undefined' && typeof LiveSpeechEngine.toggle === 'function') {
        try {
            const active = LiveSpeechEngine.toggle();
            const btn = document.getElementById('btnAudioToggle');
            if (btn) {
                btn.innerHTML = active 
                    ? '<i class="fa-solid fa-volume-high text-xs text-emerald-400"></i> <span>Tắt Âm Thanh</span>'
                    : '<i class="fa-solid fa-volume-xmark text-xs"></i> <span>Mở Âm Thanh MC</span>';
            }
        } catch (e) {
            console.warn('[Live] toggleAudioSpeech warning:', e);
        }
    }
}

let isLiveVideoMuted = false;
function toggleLiveVideoAudio() {
    isLiveVideoMuted = !isLiveVideoMuted;
    try {
        const iframe = document.getElementById('overlayPreviewFrame');
        if (iframe && iframe.contentWindow) {
            const vid = iframe.contentWindow.document.getElementById('overlay-live-video');
            const pip = iframe.contentWindow.document.getElementById('overlay-pip-video');
            if (vid) {
                vid.muted = isLiveVideoMuted;
                vid.volume = isLiveVideoMuted ? 0 : 0.8;
                if (!isLiveVideoMuted) vid.play().catch(() => {});
            }
            if (pip) {
                pip.muted = isLiveVideoMuted;
                pip.volume = isLiveVideoMuted ? 0 : 0.8;
                if (!isLiveVideoMuted) pip.play().catch(() => {});
            }
        }
    } catch(e) {}
    const btn = document.getElementById('btnLiveVideoAudio');
    if (btn) {
        btn.innerHTML = isLiveVideoMuted 
            ? '<i class="fa-solid fa-volume-xmark text-slate-400"></i> <span>Mở Tiếng Video</span>'
            : '<i class="fa-solid fa-volume-high text-sky-400"></i> <span>Tiếng Video Stream (100%)</span>';
    }
}

function playFx(type) {
    if (typeof LiveSpeechEngine !== 'undefined') {
        try {
            if (typeof LiveSpeechEngine.unlockAudioContext === 'function') {
                LiveSpeechEngine.unlockAudioContext();
            }
            if (type === 'ting' && typeof LiveSpeechEngine.playTingTing === 'function') {
                LiveSpeechEngine.playTingTing();
                appendChatLog('🔔 Hiệu Ứng', 'Đã phát tiếng chuông Ting Ting mở giỏ hàng!');
            } else if (type === 'deal' && typeof LiveSpeechEngine.playDealAlert === 'function') {
                LiveSpeechEngine.playDealAlert();
                appendChatLog('⚡ Hiệu Ứng', 'Đã phát còi cảnh báo Deal Sốc / Flash Sale!');
            } else if (type === 'celebrate' && typeof LiveSpeechEngine.playOrderCelebration === 'function') {
                LiveSpeechEngine.playOrderCelebration();
                appendChatLog('🎉 Hiệu Ứng', 'Đã phát nhạc pháo hoa mừng đơn hàng mới!');
            }
        } catch (e) {
            console.warn('[Live] playFx warning:', e);
        }
    }
}

async function loadIndustryPreset(industry) {
    // Visual: mark loading state
    const badge = document.getElementById('presetLoadingBadge');
    if (badge) badge.classList.remove('hidden');

    // Deactivate all preset chips, activate selected
    ['fashion', 'cosmetics', 'home', 'accessories'].forEach(k => {
        const btn = document.getElementById(`presetBtn${k.charAt(0).toUpperCase() + k.slice(1)}`);
        if (btn) btn.classList.remove('active');
    });
    const activeBtn = document.getElementById(`presetBtn${industry.charAt(0).toUpperCase() + industry.slice(1)}`);
    if (activeBtn) activeBtn.classList.add('active');

    try {
        const res = await fetch('/api/campaign/load_preset', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ industry })
        });
        const data = await res.json();

        if (badge) badge.classList.add('hidden');

        if (data.status === 'success') {
            // Update status widget product name immediately
            const pName = document.getElementById('statusProdName');
            if (pName) pName.textContent = data.product_name || '—';

            // Build segment preview for chat log
            const segPreview = (data.segments || [])
                .map(s => `<div class="flex items-start gap-1.5 text-[11px]">
                    <span class="text-slate-500 font-mono w-4 shrink-0">${s.segment_index}.</span>
                    <span class="text-slate-300">${s.title}</span>
                </div>`)
                .join('');

            appendChatLog(
                '📦 Bộ Kịch Bản Mẫu',
                `${data.message}`,
                `<div class="flex flex-col gap-1 mt-1">${segPreview}</div>`
            );

            // Refresh state
            pollState();
        } else {
            if (badge) badge.classList.add('hidden');
            appendChatLog('⚠️ Lỗi Nạp Kịch Bản', data.message || 'Không thể nạp bộ kịch bản. Vui lòng thử lại.');
        }
    } catch (e) {
        if (badge) badge.classList.add('hidden');
        appendChatLog('⚠️ Lỗi Kết Nối', 'Không kết nối được server. Vui lòng kiểm tra kết nối mạng.');
        console.warn('[loadIndustryPreset] fetch error:', e);
    }
}


// Helper to temporarily lock/unlock action buttons during async calls
function setButtonLoading(btn, isLoading, loadingText = 'Đang xử lý...') {
    if (!btn) return;
    if (isLoading) {
        btn.dataset.originalHtml = btn.innerHTML;
        btn.disabled = true;
        btn.style.pointerEvents = 'none';
        btn.style.opacity = '0.6';
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> <span>${loadingText}</span>`;
    } else {
        btn.disabled = false;
        btn.style.pointerEvents = 'auto';
        btn.style.opacity = '1';
        if (btn.dataset.originalHtml) {
            btn.innerHTML = btn.dataset.originalHtml;
            delete btn.dataset.originalHtml;
        }
    }
}

// Commerce API Callbacks
async function setOperatingMode(mode, targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang lưu...');
    try {
        const res = await fetch('/api/commerce/mode', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mode: mode })
        });
        const data = await res.json();
        if (data.status === 'success') {
            updateOperatingModeUI(mode);
            showToast(`Đã chuyển sang chế độ: ${mode}`, 'info');
        }
    } catch (e) {
        showToast('Lỗi chuyển chế độ: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerFlashSale(discountPercent, targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang kích hoạt...');
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.playDealAlert();
    }
    try {
        const res = await fetch('/api/commerce/flash_sale', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ discount_percent: discountPercent, duration_s: 180 })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast(`⚡ Đã kích hoạt Flash Sale -${discountPercent}%!`, 'info');
            pollState();
        } else {
            showToast('⚠️ Flash Sale: ' + data.message, 'warn');
        }
    } catch (e) {
        showToast('Lỗi Flash Sale: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerPinProduct(productId, targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang ghim...');
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.playTingTing();
    }
    try {
        const res = await fetch('/api/commerce/pin', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast(`📌 Đã ghim sản phẩm: ${productId}`, 'info');
            pollState();
        } else {
            const msg = data.message || 'Không thể ghim sản phẩm lên live';
            showToast('⚠️ Từ chối ghim sản phẩm: ' + msg, 'warn');
            appendChatLog('⚠️ Cảnh Báo Ghim', msg);
        }
    } catch (e) {
        showToast('Lỗi ghim sản phẩm: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerUnpin(targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang gỡ...');
    try {
        const res = await fetch('/api/commerce/unpin', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast('Đã gỡ ghim sản phẩm', 'info');
            pollState();
        } else {
            const msg = data.message || 'Không thể gỡ ghim sản phẩm';
            showToast('⚠️ Từ chối gỡ ghim: ' + msg, 'warn');
            appendChatLog('⚠️ Cảnh Báo Gỡ Ghim', msg);
        }
    } catch (e) {
        showToast('Lỗi gỡ ghim: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerActivateProduct(productId, targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang chọn...');
    try {
        const res = await fetch('/api/commerce/activate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast(`🎯 Đã chọn tâm điểm sản phẩm: ${productId}`, 'info');
            pollState();
        } else {
            const msg = data.message || 'Không thể kích hoạt sản phẩm';
            showToast('⚠️ Từ chối chọn tâm điểm: ' + msg, 'warn');
            appendChatLog('⚠️ Cảnh Báo Sản Phẩm', msg);
        }
    } catch (e) {
        showToast('Lỗi chọn tâm điểm: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerObsAutoSetup(targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang mở OBS...');
    try {
        const res = await fetch('/api/obs/auto_setup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        showToast(data.message || 'Đã gửi lệnh cấu hình OBS 9:16', data.status === 'success' ? 'info' : 'warn');
    } catch (e) {
        showToast('Lỗi kết nối OBS: ' + e, 'error');
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function triggerEmergencyStop(targetBtn = null) {
    if (confirm('Bạn có chắc chắn muốn DỪNG KHẨN CẤP toàn bộ phiên Live không?')) {
        setButtonLoading(targetBtn, true, 'Đang dừng...');
        if (typeof LiveSpeechEngine !== 'undefined') {
            LiveSpeechEngine.emergencyStop();
        }
        try {
            await fetch('/api/show/emergency_stop', { method: 'POST' });
            showToast('🛑 Đã kích hoạt DỪNG KHẨN CẤP!', 'danger');
            pollState();
        } catch (e) {
        } finally {
            setButtonLoading(targetBtn, false);
        }
    }
}

// Simulator Callbacks (Protected by Safety Guardrails & Anti-Double-Submit)
async function injectSimulatedComment(type, targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang gửi...');
    let msg = 'Shop tư vấn size L giúp mình với ạ';
    let name = 'Hoàng Nam';
    if (type === 'price') {
        msg = 'Sao giá đắt thế shop ơi, có bớt không?';
        name = 'Thùy Linh';
    }
    try {
        const res = await fetch('/api/commerce/simulate_comment', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_name: name, message: msg })
        });
        const data = await res.json();
        if (data.status === 'success') {
            appendChatLog(name, msg, data.ai_decision?.speech_text);
            if (typeof LiveSpeechEngine !== 'undefined' && data.ai_decision?.speech_text) {
                LiveSpeechEngine.speak(data.ai_decision.speech_text);
            }
        } else {
            appendChatLog('🛡️ Safety Guardrail', data.message || 'Tính năng giả lập đang bị khóa trong phiên live thật.');
        }
    } catch (e) {
        appendChatLog('⚠️ Lỗi Giả Lập', 'Lỗi gửi yêu cầu giả lập: ' + e);
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

async function injectSimulatedOrder(targetBtn = null) {
    setButtonLoading(targetBtn, true, 'Đang gửi đơn...');
    try {
        const res = await fetch('/api/commerce/simulate_order', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ buyer_name: 'Khách Đặt Hàng Live' })
        });
        const data = await res.json();
        if (data.status === 'success') {
            if (typeof LiveSpeechEngine !== 'undefined') {
                LiveSpeechEngine.playOrderCelebration();
            }
            appendChatLog('🎉 TikTok Shop', `Đơn hàng mới: ${data.order_id} (${data.amount_vnd ? data.amount_vnd.toLocaleString('vi-VN') + 'đ' : ''})`, 'Đã kích hoạt pháo hoa chúc mừng đơn hàng!');
            pollState();
        } else {
            appendChatLog('🛡️ Safety Guardrail', data.message || 'Tính năng giả lập đơn hàng đang bị khóa trong phiên Live thật.');
        }
    } catch (e) {
        appendChatLog('⚠️ Lỗi Giả Lập', 'Lỗi gửi đơn giả lập: ' + e);
    } finally {
        setButtonLoading(targetBtn, false);
    }
}

function escapeHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function appendChatLog(user, message, aiReply) {
    const log = document.getElementById('liveChatLog');
    if (!log) return;
    const safeUser = escapeHtml(user);
    const safeMsg = escapeHtml(message);
    const safeReply = aiReply ? escapeHtml(aiReply) : null;
    const timeStr = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });

    const item = document.createElement('div');
    item.className = 'p-2.5 rounded-xl bg-dark-950 border border-dark-800 flex flex-col gap-1';
    item.innerHTML = `
        <div class="flex items-center justify-between text-slate-400 text-[11px]">
            <strong class="text-sky-400">${safeUser}</strong>
            <span class="font-mono text-[10px] text-slate-500">${timeStr}</span>
        </div>
        <p class="text-slate-200 font-medium">${safeMsg}</p>
        ${safeReply ? `
            <div class="mt-1 p-2 rounded-lg bg-purple-950/40 border border-purple-800/40 text-purple-200 text-[11px]">
                🤖 <strong>AI Phản Hồi:</strong> ${safeReply}
            </div>
        ` : ''}
    `;
    log.prepend(item);
}

// =========================================================
// REAL TIKTOK LIVE REAL-TIME CONNECTOR
// =========================================================

let isTikTokLiveConnected = false;

async function toggleTikTokLiveConnect() {
    const txtUser = document.getElementById('txtTikTokUsername');
    const badge = document.getElementById('tiktokStatusBadge');
    const btn = document.getElementById('btnTikTokConnect');

    if (isTikTokLiveConnected) {
        // Disconnect
        try {
            const res = await fetch('/api/tiktok/disconnect', { method: 'POST' });
            const data = await res.json();
            isTikTokLiveConnected = false;
            if (badge) {
                badge.textContent = 'Chưa kết nối';
                badge.className = 'text-[10px] font-bold text-slate-500';
            }
            if (btn) {
                btn.innerHTML = '<i class="fa-solid fa-tower-broadcast text-[10px]"></i> <span>Kết Nối</span>';
                btn.className = 'py-1.5 px-3 bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white text-xs font-bold rounded-xl flex items-center gap-1 transition';
            }
            appendChatLog('📡 TikTok Live', 'Đã ngắt kết nối khỏi phòng TikTok Live.');
            showToast('Đã ngắt kết nối khỏi phòng TikTok Live.', 'info');
        } catch (e) {
            showToast('Lỗi ngắt kết nối: ' + e, 'error');
        }
    } else {
        // Connect
        const username = (txtUser ? txtUser.value : '').trim();
        if (!username) {
            showToast('Vui lòng nhập tên tài khoản TikTok (ví dụ: @shop_name).', 'warn');
            if (txtUser) txtUser.focus();
            return;
        }
        if (badge) badge.textContent = 'Đang kết nối...';

        try {
            const res = await fetch('/api/tiktok/connect', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: username })
            });
            const data = await res.json();
            if (data.status === 'success') {
                isTikTokLiveConnected = true;
                if (badge) {
                    badge.textContent = `🟢 Đang nhận live: ${data.username}`;
                    badge.className = 'text-[10px] font-bold text-emerald-400 animate-status-pulse';
                }
                if (btn) {
                    btn.innerHTML = '<i class="fa-solid fa-circle-stop text-[10px]"></i> <span>Ngắt Kết Nối</span>';
                    btn.className = 'py-1.5 px-3 bg-dark-800 hover:bg-dark-750 text-rose-400 border border-rose-800/40 text-xs font-bold rounded-xl flex items-center gap-1 transition';
                }
                appendChatLog('📡 TikTok Live', data.message || `Đã kết nối thành công phòng live: ${data.username}`);
                showToast(`🟢 Đã kết nối phòng TikTok Live: ${data.username}`, 'info');
            } else {
                if (badge) {
                    badge.textContent = 'Lỗi kết nối';
                    badge.className = 'text-[10px] font-bold text-rose-400';
                }
                showToast(data.message || 'Không thể kết nối phòng TikTok Live.', 'error');
            }
        } catch (e) {
            if (badge) {
                badge.textContent = 'Lỗi kết nối';
                badge.className = 'text-[10px] font-bold text-rose-400';
            }
            showToast('Lỗi kết nối TikTok Live: ' + e, 'error');
        }
    }
}

async function pollTikTokStatus() {
    try {
        const res = await fetch('/api/tiktok/status');
        if (res.ok) {
            const data = await res.json();
            if (data.connected && !isTikTokLiveConnected) {
                isTikTokLiveConnected = true;
                const badge = document.getElementById('tiktokStatusBadge');
                const btn = document.getElementById('btnTikTokConnect');
                if (btn) {
                    btn.innerHTML = '<i class="fa-solid fa-circle-stop text-[10px]"></i> <span>Ngắt Kết Nối</span>';
                    btn.className = 'py-1.5 px-3 bg-dark-800 hover:bg-dark-750 text-rose-400 border border-rose-800/40 text-xs font-bold rounded-xl flex items-center gap-1 transition';
                }
            }
        }
    } catch (e) {}
}

async function setMCPosition(position, floatingMode = 'AUTO_ROAM') {
    try {
        const res = await fetch('/api/mc/position', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ position: position, floating_mode: floatingMode })
        });
        const data = await res.json();
        if (data.status === 'success') {
            pollState();
        }
    } catch (e) {
        console.warn('[setMCPosition] error:', e);
    }
}

// =========================================================================
// ⚡ QUICK-ACTIONS LIVE CONTROLLER
// =========================================================================

let quickCurrentMCPos = 'BOTTOM_RIGHT';
let quickIsMCHidden = false;
let quickIsBGMMuted = false;

async function quickToggleMCPos() {
    quickCurrentMCPos = (quickCurrentMCPos === 'BOTTOM_RIGHT') ? 'BOTTOM_LEFT' : 'BOTTOM_RIGHT';
    const label = document.getElementById('labelQuickMCPos');
    if (label) {
        label.innerText = (quickCurrentMCPos === 'BOTTOM_RIGHT') ? 'Đổi Góc (Phải)' : 'Đổi Góc (Trái)';
    }

    // Call API and update local storage for overlay
    await setMCPosition(quickCurrentMCPos, 'FIXED');
    try {
        const raw = localStorage.getItem('scmd_studio_custom_config');
        const cfg = raw ? JSON.parse(raw) : { layer3: {} };
        cfg.layer3 = cfg.layer3 || {};
        cfg.layer3.position = (quickCurrentMCPos === 'BOTTOM_RIGHT') ? 'MID_RIGHT' : 'MID_LEFT';
        localStorage.setItem('scmd_studio_custom_config', JSON.stringify(cfg));
    } catch(e) {}
    
    const side = quickCurrentMCPos === 'BOTTOM_RIGHT' ? 'Góc Phải' : 'Góc Trái';
    appendChatLog('🎬 Đạo Diễn', `Đã chuyển vị trí MC Ảo sang ${side} để không che sản phẩm.`);
    recordClientActivity(
        'SHOP_OWNER',
        'SWITCH_MC_POS',
        `Chủ shop bấm Đổi Góc MC -> ${side}`,
        `MC Ảo chuyển góc bay nổi sang ${side} (0ms latency sync)`,
        { position: quickCurrentMCPos }
    );
}

async function quickToggleMCVisibility() {
    quickIsMCHidden = !quickIsMCHidden;
    const label = document.getElementById('labelQuickMCHide');
    const icon = document.getElementById('iconQuickMCHide');
    const btn = document.getElementById('btnQuickMCHide');

    if (quickIsMCHidden) {
        if (label) label.innerText = 'Hiện MC';
        if (icon) icon.className = 'fa-solid fa-eye-slash text-slate-400';
        if (btn) btn.className = 'py-2 px-2 rounded-xl bg-red-950/40 hover:bg-red-900/60 border border-red-800/40 text-red-300 flex items-center justify-center gap-1.5 transition shadow';
        appendChatLog('🤖 MC Ảo', 'Đã tạm ẩn MC Ảo trên màn hình live.');
        recordClientActivity('SHOP_OWNER', 'TOGGLE_MC_HIDE', 'Chủ shop bấm Ẩn MC', 'MC Ảo tạm ẩn trên màn hình Live Monitor & Overlay');
    } else {
        if (label) label.innerText = 'Ẩn MC';
        if (icon) icon.className = 'fa-solid fa-eye text-purple-400';
        if (btn) btn.className = 'py-2 px-2 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 flex items-center justify-center gap-1.5 transition shadow';
        appendChatLog('🤖 MC Ảo', 'Đã bật lại MC Ảo trên màn hình live.');
        recordClientActivity('SHOP_OWNER', 'TOGGLE_MC_SHOW', 'Chủ shop bấm Hiện MC', 'MC Ảo hiển thị lại trên màn hình Live');
    }

    try {
        const raw = localStorage.getItem('scmd_studio_custom_config');
        const cfg = raw ? JSON.parse(raw) : { layer3: {} };
        cfg.layer3 = cfg.layer3 || {};
        cfg.layer3.enabled = !quickIsMCHidden;
        localStorage.setItem('scmd_studio_custom_config', JSON.stringify(cfg));
    } catch(e) {}
}

function quickToggleBGM() {
    quickIsBGMMuted = !quickIsBGMMuted;
    const label = document.getElementById('labelQuickBGM');
    const icon = document.getElementById('iconQuickBGM');
    const btn = document.getElementById('btnQuickBGM');

    if (typeof toggleMusic === 'function') {
        toggleMusic();
    }

    if (quickIsBGMMuted) {
        if (label) label.innerText = 'Bật BGM';
        if (icon) icon.className = 'fa-solid fa-volume-xmark text-slate-400';
        if (btn) btn.className = 'py-2 px-2 rounded-xl bg-dark-900 border border-slate-700 text-slate-400 flex items-center justify-center gap-1.5 transition shadow';
        recordClientActivity('SHOP_OWNER', 'MUTE_BGM', 'Chủ shop bấm Tắt Nhạc Nền (BGM)', 'Hệ thống đã tắt nhạc nền phòng live');
    } else {
        if (label) label.innerText = 'Tắt BGM';
        if (icon) icon.className = 'fa-solid fa-music text-pink-400';
        if (btn) btn.className = 'py-2 px-2 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 flex items-center justify-center gap-1.5 transition shadow';
        recordClientActivity('SHOP_OWNER', 'UNMUTE_BGM', 'Chủ shop bấm Bật Nhạc Nền (BGM)', 'Hệ thống đã kích hoạt nhạc nền phòng live');
    }
}

async function quickTriggerCelebration() {
    if (typeof playFx === 'function') {
        playFx('celebrate');
    }

    appendChatLog('🎉 Ăn Mừng', '✨ Chatbot thực hiện động tác xoay vòng ăn mừng đơn hàng mới!');
    recordClientActivity(
        'SHOP_OWNER',
        'TRIGGER_CELEBRATION',
        'Chủ shop bấm Ăn Mừng Đơn Hàng Mới',
        'Kích hoạt hoạt ảnh xoay 360 độ của MC 3D + Pháo hoa toast + Nhạc chúc mừng'
    );

    try {
        await fetch('/api/events/inject', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                event_type: 'ORDER',
                user_name: 'Khách VIP Live',
                text: 'Vừa đặt mua thành công siêu phẩm!',
                total_amount: 299000
            })
        });
    } catch(e) {}
}

async function quickUrgeOrder() {
    const ctas = [
        "Dạ sản phẩm đang có giá ưu đãi cực tốt trong phiên live, quý khách nhanh tay bấm vào giỏ hàng góc trái màn hình để nhận voucher nhé ạ!",
        "Chỉ còn số lượng có hạn thôi ạ, anh chị nhanh tay chốt đơn kẻo hết size chuẩn đẹp nha!",
        "Shop em cam kết hàng chính hãng 100%, bảo hành đổi trả miễn phí, anh chị yên tâm đặt mua ngay hôm nay ạ!"
    ];
    const cta = ctas[Math.floor(Math.random() * ctas.length)];
    appendChatLog('📢 Chatbot Giục Mua', cta);
    recordClientActivity(
        'SHOP_OWNER',
        'URGE_ORDER',
        'Chủ shop bấm Chatbot Giục Mua',
        `AI phát lời thoại giục chốt đơn qua TTS: "${cta.substring(0, 45)}..."`,
        { text: cta }
    );

    try {
        await fetch('/api/events/inject', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                event_type: 'COMMENT',
                user_name: 'Khách Live',
                text: 'Shop ơi áo này có ưu đãi gì không ạ?'
            })
        });
    } catch(e) {}

    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.speak(cta, { interrupt: true });
    }
}

// =========================================================================
// 📜 SYSTEM ACTIVITY DIARY UI CONTROLLER (Nhật Ký Hoạt Động Hệ Thống)
// =========================================================================

let activeDiaryTab = 'chat';
let lastDiaryEntryId = null;

function switchDiaryTab(tab) {
    activeDiaryTab = tab;
    const btnChat = document.getElementById('tabDiaryChat');
    const btnSys = document.getElementById('tabDiarySystem');
    const chatLog = document.getElementById('liveChatLog');
    const sysLog = document.getElementById('systemActivityDiaryLog');

    if (tab === 'chat') {
        if (btnChat) btnChat.className = 'px-2 py-0.5 rounded bg-brand-500 text-dark-950 transition';
        if (btnSys) btnSys.className = 'px-2 py-0.5 rounded text-slate-400 hover:text-slate-200 transition';
        if (chatLog) chatLog.style.display = 'flex';
        if (sysLog) sysLog.style.display = 'none';
    } else {
        if (btnChat) btnChat.className = 'px-2 py-0.5 rounded text-slate-400 hover:text-slate-200 transition';
        if (btnSys) btnSys.className = 'px-2 py-0.5 rounded bg-purple-500 text-dark-950 font-black transition';
        if (chatLog) chatLog.style.display = 'none';
        if (sysLog) {
            sysLog.style.display = 'flex';
            fetchActivityDiary();
        }
    }
}

async function recordClientActivity(actor, actionType, userLabel, systemReaction, payload = {}, stateMutation = {}) {
    try {
        await fetch('/api/activity/diary/record', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                actor: actor || 'SHOP_OWNER',
                action_type: actionType,
                user_action_label: userLabel,
                system_reaction: systemReaction,
                payload: payload,
                state_mutation: stateMutation
            })
        });
        if (activeDiaryTab === 'system') {
            fetchActivityDiary();
        }
    } catch(e) {}
}

async function fetchActivityDiary() {
    const container = document.getElementById('systemActivityDiaryLog');
    if (!container) return;

    try {
        const res = await fetch('/api/activity/diary?limit=30');
        if (res.ok) {
            const data = await res.json();
            const activities = data.activities || [];
            if (activities.length === 0) {
                container.innerHTML = `
                    <div class="p-3 text-center text-slate-500 text-[11px] font-mono">
                        Chưa có nhật ký hoạt động nào. Hãy thao tác trên Dashboard để ghi nhận!
                    </div>
                `;
                return;
            }

            container.innerHTML = activities.map(item => {
                const isOwner = item.actor === 'SHOP_OWNER';
                const isViewer = item.actor === 'VIEWER';
                const actorIcon = isOwner ? '👤 Chủ Shop' : (isViewer ? '👩 Khách Hàng' : '🤖 Hệ Thống AI');
                const actorBadgeColor = isOwner ? 'bg-sky-500/20 text-sky-400 border-sky-500/30' : (isViewer ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30' : 'bg-purple-500/20 text-purple-400 border-purple-500/30');

                const time = item.timestamp ? new Date(item.timestamp).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : 'Vừa xong';

                return `
                    <div class="p-2 rounded-xl bg-dark-950 border border-dark-800 flex flex-col gap-1">
                        <div class="flex items-center justify-between text-[10px]">
                            <span class="px-1.5 py-0.2 rounded border font-bold ${actorBadgeColor}">${actorIcon}</span>
                            <span class="font-mono text-slate-500">${time}</span>
                        </div>
                        <div class="text-[11px] font-bold text-slate-200">
                            👉 ${escapeHtml(item.user_action_label || item.action_type)}
                        </div>
                        <div class="p-1.5 rounded-lg bg-dark-900 border border-dark-750 text-[10px] text-emerald-300 font-medium">
                            ⚡ <strong>Hệ thống:</strong> ${escapeHtml(item.system_reaction || 'Đã thực thi')}
                        </div>
                    </div>
                `;
            }).join('');
        }
    } catch(e) {}
}

// Background auto-refresh of Activity Diary every 4 seconds
setInterval(() => {
    if (activeDiaryTab === 'system') {
        fetchActivityDiary();
    }
}, 4000);




```


======================================================================
### FILE: `ui/chroma_avatar.js` (255 lines)
======================================================================

```javascript
/**
 * SCMD 3D Studio-Grade Real-Time ChromaKey Avatar Engine (WebGL 60FPS)
 *
 * Mathematically calibrated to:
 * 1. Remove 100% of green backgrounds (bright green, dark olive green, shadows, gradients).
 * 2. Guarantee 100% OPAQUE solid white ceramic robot body, silver joints, cyan eyes, and pink cheeks.
 * 3. Complete Green Spill Suppression (Despill) with zero halo/fringe.
 */

class ChromaAvatarPlayer {
    constructor(canvas) {
        this.canvas = canvas;
        this.gl = canvas.getContext('webgl', { premultipliedAlpha: false, alpha: true }) ||
                  canvas.getContext('experimental-webgl', { premultipliedAlpha: false, alpha: true });

        this.video = document.createElement('video');
        this.video.autoplay = true;
        this.video.loop = true;
        this.video.muted = true;
        this.video.playsInline = true;
        this.video.crossOrigin = 'anonymous';

        this.currentClipKey = '';
        this.isReady = false;
        this.hasError = false;
        this.isPlaying = false;

        this.clips = {
            IDLE: '/assets/avatar/idle.mp4',
            SPEAKING: '/assets/avatar/speaking.mp4',
            RAISE_SIGN: '/assets/avatar/raise_sign.mp4',
            CELEBRATE: '/assets/avatar/celebrate.mp4'
        };

        this.video.addEventListener('playing', () => {
            this.isPlaying = true;
            this.hasError = false;
        });

        this.video.addEventListener('error', (e) => {
            console.warn('[ChromaAvatar] Video load failed, falling back to 3D Canvas:', e);
            this.hasError = true;
            this.isPlaying = false;
        });

        if (this.gl) {
            this._initWebGL();
        } else {
            console.warn('[ChromaAvatar] WebGL not available on canvas.');
            this.hasError = true;
        }

        // Start with IDLE clip
        this.setClip('IDLE');
    }

    _initWebGL() {
        const gl = this.gl;

        const vsSource = `
            attribute vec2 a_position;
            attribute vec2 a_texCoord;
            varying vec2 v_texCoord;
            void main() {
                gl_Position = vec4(a_position, 0.0, 1.0);
                v_texCoord = vec2(a_texCoord.x, 1.0 - a_texCoord.y);
            }
        `;

        const fsSource = `
            precision mediump float;
            uniform sampler2D u_image;
            varying vec2 v_texCoord;

            void main() {
                vec4 color = texture2D(u_image, v_texCoord);
                float r = color.r;
                float g = color.g;
                float b = color.b;

                // Max and Min of Red and Blue
                float maxRB = max(r, b);
                float minRB = min(r, b);

                // Green must strictly exceed BOTH Red and Blue
                float diffR = g - r;
                float diffB = g - b;
                float greenExcess = min(diffR, diffB);

                // Overall color saturation: protects white/silver/gray/black where saturation is tiny
                float maxC = max(g, maxRB);
                float minC = min(g, minRB);
                float saturation = maxC - minC;

                // 1. Strict Green Keying Condition:
                // - greenExcess > 0.06 (Green clearly higher than both R & B)
                // - saturation > 0.12 (Eliminates whites, grays, silvers from being keyed)
                // - green luma > 0.12 (Eliminates dark shadows on black)
                float isGreenDominant = smoothstep(0.04, 0.14, greenExcess);
                float isSaturated = smoothstep(0.09, 0.20, saturation);
                float isGreenLuma = smoothstep(0.08, 0.20, g);

                float isGreen = isGreenDominant * isSaturated * isGreenLuma;

                // Smooth Alpha
                float alpha = 1.0 - isGreen;

                // 2. Despill: Suppress green fringe on edges without darkening white/cyan/pink
                vec3 cleanRGB = color.rgb;
                if (cleanRGB.g > maxRB) {
                    cleanRGB.g = maxRB;
                }

                // Premultiplied alpha output
                gl_FragColor = vec4(cleanRGB * alpha, alpha);
            }
        `;

        const vs = this._compileShader(gl.VERTEX_SHADER, vsSource);
        const fs = this._compileShader(gl.FRAGMENT_SHADER, fsSource);

        if (!vs || !fs) {
            this.hasError = true;
            return;
        }

        this.program = gl.createProgram();
        gl.attachShader(this.program, vs);
        gl.attachShader(this.program, fs);
        gl.linkProgram(this.program);

        if (!gl.getProgramParameter(this.program, gl.LINK_STATUS)) {
            console.error('[ChromaAvatar] Shader link failed:', gl.getProgramInfoLog(this.program));
            this.hasError = true;
            return;
        }

        gl.useProgram(this.program);

        // Quad geometry (Full Canvas)
        const positionBuffer = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([
            -1.0, -1.0,
             1.0, -1.0,
            -1.0,  1.0,
            -1.0,  1.0,
             1.0, -1.0,
             1.0,  1.0,
        ]), gl.STATIC_DRAW);

        const aPosition = gl.getAttribLocation(this.program, 'a_position');
        gl.enableVertexAttribArray(aPosition);
        gl.vertexAttribPointer(aPosition, 2, gl.FLOAT, false, 0, 0);

        // Texture coordinates
        const texCoordBuffer = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, texCoordBuffer);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([
            0.0, 0.0,
            1.0, 0.0,
            0.0, 1.0,
            0.0, 1.0,
            1.0, 0.0,
            1.0, 1.0,
        ]), gl.STATIC_DRAW);

        const aTexCoord = gl.getAttribLocation(this.program, 'a_texCoord');
        gl.enableVertexAttribArray(aTexCoord);
        gl.vertexAttribPointer(aTexCoord, 2, gl.FLOAT, false, 0, 0);

        // Texture creation
        this.texture = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, this.texture);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);

        // Enable alpha blending
        gl.enable(gl.BLEND);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

        this.isReady = true;
    }

    _compileShader(type, source) {
        const gl = this.gl;
        const shader = gl.createShader(type);
        gl.shaderSource(shader, source);
        gl.compileShader(shader);
        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
            console.error('[ChromaAvatar] Compile error:', gl.getShaderInfoLog(shader));
            gl.deleteShader(shader);
            return null;
        }
        return shader;
    }

    setClip(key) {
        if (this.currentClipKey === key && this.video.src) return;
        const targetSrc = this.clips[key] || this.clips.IDLE;
        this.currentClipKey = key;
        
        this.video.src = targetSrc;
        this.video.currentTime = 0;
        this.video.play().catch(e => {
            if (e.name !== 'AbortError' && e.name !== 'NotAllowedError') {
                console.warn(`[ChromaAvatar] Could not autoplay ${key}:`, e);
            }
        });
    }

    updateState(telemetry) {
        if (!telemetry) return;

        const isSpeaking = telemetry.assistant_state === 'SPEAKING' || 
                           !!telemetry.current_audio_action_id || 
                           (typeof window !== 'undefined' && !!window.isMCMouthSpeaking);
        const mcAction = telemetry.current_mc_action_id || telemetry.mc_state || '';
        const isFlash = (telemetry.discount_percent > 0) || (telemetry.pinned_product && telemetry.pinned_product.is_flash_sale);

        if (mcAction.includes('CELEBRATE') || telemetry.current_mc_action_type === 'CELEBRATE') {
            this.setClip('CELEBRATE');
        } else if (isFlash || telemetry.pinned_product || mcAction.includes('POINT') || mcAction.includes('PRESENT')) {
            this.setClip('RAISE_SIGN');
        } else if (isSpeaking) {
            this.setClip('SPEAKING');
        } else {
            this.setClip('IDLE');
        }
    }

    render() {
        if (!this.isReady || this.hasError || !this.gl || this.video.readyState < 2) {
            return false;
        }

        const gl = this.gl;
        gl.viewport(0, 0, this.canvas.width, this.canvas.height);
        gl.clearColor(0.0, 0.0, 0.0, 0.0);
        gl.clear(gl.COLOR_BUFFER_BIT);

        gl.useProgram(this.program);
        gl.bindTexture(gl.TEXTURE_2D, this.texture);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, this.video);

        gl.drawArrays(gl.TRIANGLES, 0, 6);
        return true;
    }
}

if (typeof window !== 'undefined') {
    window.ChromaAvatarPlayer = ChromaAvatarPlayer;
}

```


======================================================================
### FILE: `ui/index.html` (584 lines)
======================================================================

```html
<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SCMD Auto Live Pro — AI Autonomous Live Commerce Control Center</title>
  
  <!-- Tailwind CSS & FontAwesome Icons -->
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700;800&display=swap" rel="stylesheet">

  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          },
          colors: {
            brand: {
              400: '#34d399',
              500: '#10b981',
              600: '#059669',
            },
            dark: {
              950: '#06080e',
              900: '#0d1322',
              850: '#131b2e',
              800: '#1a243b',
              750: '#23304d',
              700: '#2d3a58',
              600: '#475569'
            }
          }
        }
      }
    }
  </script>

  <style>
    body {
      background-color: #06080e;
      color: #f1f5f9;
      overflow-x: hidden;
    }
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: #0d1322; }
    ::-webkit-scrollbar-thumb { background: #2d3a58; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #10b981; }
    
    @keyframes pulseLive {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.35; transform: scale(0.85); }
    }
    @keyframes heroGlow {
      0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
      50% { box-shadow: 0 0 24px 4px rgba(16, 185, 129, 0.25); }
    }
    @keyframes statusPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.5; }
    }
    .animate-pulse-live { animation: pulseLive 1.4s cubic-bezier(0.4, 0, 0.6, 1) infinite; }
    .animate-hero-glow { animation: heroGlow 2.4s ease-in-out infinite; }
    .animate-status-pulse { animation: statusPulse 1.8s ease-in-out infinite; }
    .card-panel { background: #0d1322; border: 1px solid rgba(45, 58, 88, 0.7); }
    .metric-card { background: #131b2e; border: 1px solid #23304d; transition: all 0.2s ease; }
    .metric-card:hover { border-color: #3b82f6; transform: translateY(-1px); }
    .hero-btn { transition: all 0.18s cubic-bezier(0.34, 1.56, 0.64, 1); }
    .hero-btn:hover { transform: scale(1.02); }
    .hero-btn:active { transform: scale(0.98); }
    .preset-chip { transition: all 0.15s ease; border: 1px solid rgba(45, 58, 88, 0.8); }
    .preset-chip:hover { border-color: #10b981; background: rgba(16, 185, 129, 0.08); transform: translateY(-1px); }
    .preset-chip.active { border-color: #10b981; background: rgba(16, 185, 129, 0.15); }
    .status-widget { background: linear-gradient(135deg, #0d1322 0%, #131b2e 100%); border: 1px solid rgba(45, 58, 88, 0.9); }
    .sale-chip { transition: all 0.15s ease; }
    .sale-chip:hover { transform: translateY(-1px); filter: brightness(1.1); }
  </style>
</head>
<body class="min-h-screen flex flex-col font-sans selection:bg-brand-500 selection:text-white">

  <!-- ========================================================================= -->
  <!-- 1. TOP HEADER: Session State, Operating Mode, 1-Click Live & Tools        -->
  <!-- ========================================================================= -->
  <header class="w-full bg-dark-900 border-b border-dark-800 px-4 py-2 flex flex-wrap items-center justify-between gap-3 sticky top-0 z-50 shadow-md">
    
    <!-- Brand & Status -->
    <div class="flex items-center gap-3">
      <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-brand-600 to-emerald-400 flex items-center justify-center shadow-md shadow-brand-500/20 text-white font-black text-base">
        <i class="fa-solid fa-bolt"></i>
      </div>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="font-black text-sm tracking-tight text-white">SCMD AUTO LIVE PRO</h1>
          <span id="appVersionBadge" class="text-[9px] font-bold uppercase tracking-wider bg-brand-500/20 text-brand-400 border border-brand-500/30 px-1.5 py-0.5 rounded font-mono">
            v4.5.0
          </span>
          <span class="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-500/20 text-red-400 border border-red-500/30">
            <span class="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse-live"></span>
            LIVE 24/7
          </span>
        </div>
        <div class="text-[10px] text-slate-400 font-mono flex items-center gap-2">
          <span>THỜI GIAN: <strong id="liveTimerText" class="text-slate-200">00:00:00</strong></span>
          <span class="text-slate-600">|</span>
          <span id="telemetryStatusBadge" class="flex items-center gap-1 text-emerald-400 font-semibold">
            <i class="fa-solid fa-shield-halved"></i> OUTPUT VERIFIED (OBS 9:16)
          </span>
        </div>
      </div>
    </div>

    <!-- Operating Mode Selector (MANUAL / ASSISTED / AUTONOMOUS) -->
    <div class="flex items-center bg-dark-950 p-1 rounded-xl border border-dark-750">
      <button onclick="setOperatingMode('MANUAL')" id="btnModeManual" class="px-2.5 py-1 text-[11px] font-bold rounded-lg text-slate-400 hover:text-white transition">
        <i class="fa-solid fa-hand"></i> Thủ Công
      </button>
      <button onclick="setOperatingMode('ASSISTED')" id="btnModeAssisted" class="px-2.5 py-1 text-[11px] font-bold rounded-lg text-slate-400 hover:text-white transition">
        <i class="fa-solid fa-user-gear"></i> Bán Tự Động
      </button>
      <button onclick="setOperatingMode('AUTONOMOUS')" id="btnModeAutonomous" class="px-2.5 py-1 text-[11px] font-bold rounded-lg bg-brand-500 text-dark-950 shadow-sm transition">
        <i class="fa-solid fa-wand-magic-sparkles"></i> AI Tự Động 100%
      </button>
    </div>

    <!-- 1-Click Master Launch & Quick Tools -->
    <div class="flex items-center gap-2">
      <!-- 🚀 MASTER 1-CLICK LAUNCH BUTTON -->
      <button
        id="btnHeroLaunch"
        onclick="triggerMasterOneClickLive()"
        class="hero-btn animate-hero-glow py-1.5 px-3.5 bg-gradient-to-r from-emerald-500 via-brand-500 to-teal-500 text-dark-950 font-black rounded-xl shadow-md shadow-emerald-500/20 flex items-center gap-2 text-xs tracking-tight"
        aria-label="Bắt đầu phiên live bán hàng tự động"
      >
        <i class="fa-solid fa-rocket text-sm"></i>
        <span>🚀 BẮT ĐẦU TREO LIVE</span>
      </button>

      <a href="/studio.html" class="px-3 py-1.5 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-xs font-bold rounded-xl text-slate-200 flex items-center gap-1.5 transition">
        <i class="fa-solid fa-sliders text-purple-400"></i> Studio Setup
      </a>
      <button onclick="triggerObsAutoSetup()" class="px-3 py-1.5 bg-emerald-600/20 hover:bg-emerald-600/30 border border-emerald-500/40 text-emerald-300 text-xs font-bold rounded-xl flex items-center gap-1.5 transition">
        <i class="fa-solid fa-play"></i> Mở OBS 9:16
      </button>
      <button onclick="triggerEmergencyStop()" class="px-3 py-1.5 bg-red-600/20 hover:bg-red-600/30 border border-red-500/40 text-red-400 text-xs font-bold rounded-xl flex items-center gap-1.5 transition">
        <i class="fa-solid fa-hand"></i> Dừng
      </button>
    </div>
  </header>

  <!-- ========================================================================= -->
  <!-- 2. MAIN PRO WORKSPACE: 3-Column Compact Balanced Layout                   -->
  <!-- ========================================================================= -->
  <main class="flex-1 p-3 lg:p-4 grid grid-cols-1 lg:grid-cols-12 gap-3.5 max-w-[1920px] w-full mx-auto">

    <!-- ----------------------------------------------------------------------- -->
    <!-- LEFT COLUMN: 9:16 Live Stream Monitor & Overlay Feed (Cols 3.5/12)      -->
    <!-- ----------------------------------------------------------------------- -->
    <div class="lg:col-span-3 flex flex-col gap-3">
      
      <!-- Video Monitor Container -->
      <div class="card-panel rounded-2xl p-3 flex flex-col">
        <div class="flex items-center justify-between pb-2 border-b border-dark-800">
          <div class="flex items-center gap-1.5">
            <i class="fa-solid fa-tv text-brand-400 text-xs"></i>
            <span class="font-bold text-xs uppercase tracking-wider text-slate-200">Monitor Stream (9:16)</span>
          </div>
          <a href="/mc-overlay.html" target="_blank" class="text-[10px] text-sky-400 hover:underline flex items-center gap-1">
            <i class="fa-solid fa-arrow-up-right-from-square"></i> Mở Overlay
          </a>
        </div>

        <!-- 9:16 Aspect Frame (Constrained to prevent screen overflow) -->
        <div class="relative w-full aspect-[9/16] max-h-[380px] sm:max-h-[400px] bg-black rounded-xl overflow-hidden mt-2 border border-dark-750 shadow-inner mx-auto flex items-center justify-center">
          <iframe id="overlayPreviewFrame" src="/mc-overlay.html" allow="autoplay; camera; microphone" class="w-full h-full border-0 scale-100 origin-top-left"></iframe>
        </div>

        <!-- Performer Telemetry Summary -->
        <div class="mt-2 bg-dark-950 p-2 rounded-xl border border-dark-800 text-[10px] font-mono flex flex-col gap-0.5">
          <div class="flex justify-between text-slate-400">
            <span>MC Avatar:</span>
            <span class="text-brand-400 font-bold">3D Trong Suốt Bay Nổi</span>
          </div>
          <div class="flex justify-between text-slate-400">
            <span>Vị trí:</span>
            <span id="txtMCPos" class="text-purple-400 font-bold">Tự Động Bay</span>
          </div>
          <div class="flex justify-between text-slate-400">
            <span>Trạng thái:</span>
            <span id="txtFrameStatus" class="text-sky-400 font-bold">ACK RENDERED (OK)</span>
          </div>
        </div>
      </div>

      <!-- ⚡ QUICK-ACTIONS TOOLBAR (Khi Đang Live) -->
      <div class="card-panel rounded-2xl p-3 flex flex-col gap-2">
        <div class="flex items-center justify-between">
          <span class="text-[10px] font-black uppercase tracking-wider text-sky-400 flex items-center gap-1.5">
            <i class="fa-solid fa-bolt text-amber-400"></i> Phím Tác Vụ Nhanh (Quick-Actions)
          </span>
          <span class="text-[9px] font-mono text-emerald-400 font-bold bg-emerald-500/10 px-1.5 py-0.5 rounded border border-emerald-500/30">1-Click Live</span>
        </div>
        <div class="grid grid-cols-2 gap-1.5 text-[11px] font-bold">
          <button onclick="quickToggleMCPos()" id="btnQuickMCPos" class="py-2 px-2 rounded-xl bg-dark-800 hover:bg-dark-750 border border-sky-500/40 text-sky-200 flex items-center justify-center gap-1.5 transition shadow">
            <i class="fa-solid fa-arrows-left-right text-sky-400"></i>
            <span id="labelQuickMCPos">Đổi Góc MC</span>
          </button>
          <button onclick="quickToggleMCVisibility()" id="btnQuickMCHide" class="py-2 px-2 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 flex items-center justify-center gap-1.5 transition shadow">
            <i class="fa-solid fa-eye text-purple-400" id="iconQuickMCHide"></i>
            <span id="labelQuickMCHide">Ẩn/Hiện MC</span>
          </button>
          <button onclick="quickToggleBGM()" id="btnQuickBGM" class="py-2 px-2 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 flex items-center justify-center gap-1.5 transition shadow">
            <i class="fa-solid fa-music text-pink-400" id="iconQuickBGM"></i>
            <span id="labelQuickBGM">Mute/Unmute BGM</span>
          </button>
          <button onclick="quickUrgeOrder()" id="btnQuickUrge" class="py-2 px-2 rounded-xl bg-emerald-950/50 hover:bg-emerald-900/70 border border-emerald-500/40 text-emerald-200 flex items-center justify-center gap-1.5 transition shadow">
            <i class="fa-solid fa-comment-dots text-emerald-400"></i>
            <span>💬 Chatbot Giục Mua</span>
          </button>
          <button onclick="quickTriggerCelebration()" id="btnQuickCelebrate" class="col-span-2 py-2 px-2 rounded-xl bg-gradient-to-r from-amber-600/30 to-red-600/30 hover:from-amber-600/50 hover:to-red-600/50 border border-amber-500/40 text-amber-200 flex items-center justify-center gap-1.5 transition shadow">
            <i class="fa-solid fa-sparkles text-amber-400"></i>
            <span>✨ Chatbot Ăn Mừng Đơn Hàng</span>
          </button>
        </div>
      </div>

      <!-- AUDIO ATMOSPHERE CONTROLS -->
      <div class="card-panel rounded-2xl p-3 flex flex-col gap-2">
        <span class="text-[10px] font-bold uppercase tracking-widest text-slate-400 flex items-center gap-1.5">
          <i class="fa-solid fa-music text-purple-400"></i> Không Khí Live & Âm Thanh
        </span>
        <div class="grid grid-cols-2 gap-1.5">
          <button onclick="toggleMusic()" id="btnBgMusic" class="py-1.5 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition">
            <i class="fa-solid fa-music text-purple-400"></i> <span>Bật Nhạc Nền</span>
          </button>
          <button onclick="toggleAudioSpeech()" id="btnAudioToggle" class="py-1.5 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition">
            <i class="fa-solid fa-volume-high text-emerald-400"></i> <span>Âm Thanh MC</span>
          </button>
          <button onclick="toggleLiveVideoAudio()" id="btnLiveVideoAudio" class="col-span-2 py-1.5 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition">
            <i class="fa-solid fa-volume-high text-sky-400"></i> <span>Tiếng Video Stream (100%)</span>
          </button>
        </div>
        <div class="flex items-center gap-1.5">
          <button onclick="playFx('ting')" title="Tiếng chuông mở giỏ hàng" class="flex-1 py-1.5 bg-sky-950/60 hover:bg-sky-900/80 text-sky-300 border border-sky-800/40 rounded-lg text-[11px] font-bold transition">🔔 Ting</button>
          <button onclick="playFx('deal')" title="Còi Flash Sale" class="flex-1 py-1.5 bg-red-950/60 hover:bg-red-900/80 text-red-300 border border-red-800/40 rounded-lg text-[11px] font-bold transition">⚡ Deal</button>
          <button onclick="playFx('celebrate')" title="Pháo hoa đơn hàng mới" class="flex-1 py-1.5 bg-emerald-950/60 hover:bg-emerald-900/80 text-emerald-300 border border-emerald-800/40 rounded-lg text-[11px] font-bold transition">🎉 Đơn</button>
        </div>
      </div>

      <!-- Floating MC Position Controls -->
      <div class="card-panel rounded-2xl p-3 flex flex-col gap-2">
        <div class="flex items-center justify-between">
          <span class="text-[10px] font-extrabold uppercase text-slate-300 flex items-center gap-1">
            <i class="fa-solid fa-wand-magic-sparkles text-purple-400"></i> Vị Trí MC Bay Nổi
          </span>
          <span class="text-[9px] text-emerald-400 font-mono font-bold">ALPHA HUD</span>
        </div>
        <div class="grid grid-cols-2 gap-1.5 text-xs">
          <button onclick="setMCPosition('BOTTOM_RIGHT', 'AUTO_ROAM')" id="btnPosAuto" class="py-1 px-2 rounded-lg bg-purple-600/30 border border-purple-500/50 hover:bg-purple-600/50 text-purple-200 font-bold text-[10px] flex items-center justify-center gap-1 transition">
            <i class="fa-solid fa-robot text-[9px]"></i> Tự Động Bay
          </button>
          <button onclick="setMCPosition('BOTTOM_RIGHT', 'FIXED')" id="btnPosBR" class="py-1 px-2 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-300 font-bold text-[10px] flex items-center justify-center gap-1 transition">
            <i class="fa-solid fa-arrow-down-right text-[9px]"></i> Góc Phải
          </button>
          <button onclick="setMCPosition('BOTTOM_LEFT', 'FIXED')" id="btnPosBL" class="py-1 px-2 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-300 font-bold text-[10px] flex items-center justify-center gap-1 transition">
            <i class="fa-solid fa-arrow-down-left text-[9px]"></i> Góc Trái
          </button>
          <button onclick="setMCPosition('PIP_TOP_RIGHT', 'FIXED')" id="btnPosPIP" class="py-1 px-2 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-300 font-bold text-[10px] flex items-center justify-center gap-1 transition">
            <i class="fa-solid fa-arrow-up-right text-[9px]"></i> PIP Góc Trên
          </button>
        </div>
      </div>

    </div>

    <!-- ----------------------------------------------------------------------- -->
    <!-- CENTER COLUMN: Active Pinned Product & Product Queue (Cols 5/12)        -->
    <!-- ----------------------------------------------------------------------- -->
    <div class="lg:col-span-5 flex flex-col gap-3">

      <!-- Active Pinned Product Box -->
      <div class="card-panel rounded-2xl p-3.5 flex flex-col gap-2.5">
        <div class="flex items-center justify-between pb-1.5 border-b border-dark-800">
          <div class="flex items-center gap-2">
            <i class="fa-solid fa-thumbtack text-red-400 text-xs"></i>
            <span class="font-bold text-xs uppercase tracking-wider text-slate-200">Sản Phẩm Đang Ghim</span>
          </div>
          <span id="badgeFlashSale" class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-red-500/20 text-red-400 border border-red-500/30">
            🔥 ĐANG GHIM
          </span>
        </div>

        <!-- Product Card Content -->
        <div class="flex items-center gap-3 bg-dark-950 p-3 rounded-xl border border-dark-750">
          <div class="w-16 h-16 rounded-xl bg-dark-800 overflow-hidden border border-dark-700 flex-shrink-0 flex items-center justify-center">
            <img id="activeProdImg" src="/assets/images/polo.jpg" alt="Active Product" class="w-full h-full object-cover" onerror="this.onerror=null; this.src='data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'100\' height=\'100\' viewBox=\'0 0 100 100\'><rect width=\'100\' height=\'100\' fill=\'%231a243b\'/><text x=\'50\' y=\'55\' fill=\'%2310b981\' font-size=\'40\' text-anchor=\'middle\' dominant-baseline=\'middle\'>🛍️</text></svg>';">
          </div>
          <div class="flex-1 min-w-0 flex flex-col gap-0.5">
            <h3 id="activeProdName" class="font-extrabold text-xs text-white truncate">Áo Polo Thể Thao Nam Cao Cấp</h3>
            <div class="flex items-baseline gap-2">
              <span id="activeProdPrice" class="text-base font-black text-red-500">194.000đ</span>
              <span id="activeProdBasePrice" class="text-[11px] text-slate-400 line-through">299.000đ</span>
            </div>
            <div class="flex items-center gap-2 text-[11px] text-slate-400">
              <span>Kho: <strong id="activeProdStock" class="text-brand-400">50</strong></span>
              <span>•</span>
              <span>Giá sàn: <strong id="activeProdFloorPrice" class="text-slate-300">150.000đ</strong></span>
            </div>
          </div>
        </div>

        <!-- 1-Click Flash Sale & Commerce Controls -->
        <div class="grid grid-cols-4 gap-1.5 pt-0.5">
          <button onclick="triggerFlashSale(20)" class="py-1.5 px-2 bg-gradient-to-r from-amber-600/20 to-orange-600/20 hover:from-amber-600/30 hover:to-orange-600/30 border border-amber-500/30 text-amber-300 rounded-xl text-[11px] font-extrabold flex flex-col items-center transition">
            <span>-20%</span>
            <span class="text-[8px] font-normal text-amber-200/70">Flash Sale</span>
          </button>
          <button onclick="triggerFlashSale(35)" class="py-1.5 px-2 bg-gradient-to-r from-red-600/20 to-rose-600/20 hover:from-red-600/30 hover:to-rose-600/30 border border-red-500/30 text-red-300 rounded-xl text-[11px] font-extrabold flex flex-col items-center transition">
            <span>-35%</span>
            <span class="text-[8px] font-normal text-red-200/70">Deal Sốc</span>
          </button>
          <button onclick="triggerFlashSale(50)" class="py-1.5 px-2 bg-gradient-to-r from-purple-600/20 to-pink-600/20 hover:from-purple-600/30 hover:to-pink-600/30 border border-purple-500/30 text-purple-300 rounded-xl text-[11px] font-extrabold flex flex-col items-center transition">
            <span>-50%</span>
            <span class="text-[8px] font-normal text-purple-200/70">Xả Kho</span>
          </button>
          <button onclick="triggerUnpin()" class="py-1.5 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-300 rounded-xl text-[11px] font-bold flex flex-col items-center justify-center transition">
            <i class="fa-solid fa-ban text-[10px]"></i>
            <span class="text-[8px]">Gỡ Ghim</span>
          </button>
        </div>
      </div>

      <!-- INDUSTRY PRESETS & AUTOMATION CONTROLS -->
      <div class="card-panel rounded-2xl p-3 flex flex-col gap-2">
        <div class="flex items-center justify-between">
          <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Chọn Ngành Hàng & Tự Động Hóa</span>
          <span id="presetLoadingBadge" class="hidden text-[9px] font-bold text-brand-400 animate-status-pulse">Đang nạp...</span>
        </div>
        <div class="grid grid-cols-4 gap-1.5">
          <button id="presetBtnFashion" onclick="loadIndustryPreset('fashion')" class="preset-chip py-1 px-1.5 bg-dark-800 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1">
            👕 <span>Thời Trang</span>
          </button>
          <button id="presetBtnCosmetics" onclick="loadIndustryPreset('cosmetics')" class="preset-chip py-1 px-1.5 bg-dark-800 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1">
            💄 <span>Mỹ Phẩm</span>
          </button>
          <button id="presetBtnHome" onclick="loadIndustryPreset('home')" class="preset-chip py-1 px-1.5 bg-dark-800 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1">
            🍳 <span>Gia Dụng</span>
          </button>
          <button id="presetBtnAccessories" onclick="loadIndustryPreset('accessories')" class="preset-chip py-1 px-1.5 bg-dark-800 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1">
            👜 <span>Phụ Kiện</span>
          </button>
        </div>
        <div class="grid grid-cols-3 gap-1.5 pt-0.5">
          <button id="btnFlashTimer" onclick="toggleFlashTimer()" class="py-1 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1 transition">
            <span id="flashTimerIcon">⏰</span>
            <span id="flashTimerLabel">Timer: Bật</span>
          </button>
          <button id="btnSequencer" onclick="toggleSequencer()" class="py-1 px-2 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1 transition">
            <span id="sequencerIcon">🔄</span>
            <span id="sequencerLabel">Xả Kho: Tắt</span>
          </button>
          <button onclick="forceRotateProduct()" class="py-1 px-2 bg-sky-950/60 hover:bg-sky-900/80 border border-sky-800/40 text-sky-300 rounded-lg text-[10px] font-bold flex items-center justify-center gap-1 transition">
            ⏭️ <span>Đổi Sp</span>
          </button>
        </div>
      </div>

      <!-- Live Product Queue Manager -->
      <div class="card-panel rounded-2xl p-3.5 flex flex-col gap-2 flex-1">
        <div class="flex items-center justify-between pb-1.5 border-b border-dark-800">
          <div class="flex items-center gap-1.5">
            <i class="fa-solid fa-layer-group text-sky-400 text-xs"></i>
            <span class="font-bold text-xs uppercase tracking-wider text-slate-200">Hàng Đợi Sản Phẩm (Queue)</span>
          </div>
          <span id="txtQueueCount" class="text-[11px] text-slate-400 font-mono">4 sản phẩm</span>
        </div>

        <!-- Product Queue List -->
        <div id="productQueueContainer" class="flex flex-col gap-2 overflow-y-auto max-h-[260px] pr-1">
          <!-- Populated dynamically via JS -->
        </div>
      </div>

    </div>

    <!-- ----------------------------------------------------------------------- -->
    <!-- RIGHT COLUMN: Real-time Comments & Conversion Funnel (Cols 4/12)        -->
    <!-- ----------------------------------------------------------------------- -->
    <div class="lg:col-span-4 flex flex-col gap-3">

      <!-- Live Commerce KPI Funnel Card -->
      <div class="card-panel rounded-2xl p-3.5 flex flex-col gap-2.5">
        <div class="flex items-center justify-between pb-1.5 border-b border-dark-800">
          <div class="flex items-center gap-1.5">
            <i class="fa-solid fa-chart-line text-brand-400 text-xs"></i>
            <span class="font-bold text-xs uppercase tracking-wider text-slate-200">Phễu Doanh Thu & Đơn Hàng</span>
          </div>
          <span class="text-[9px] font-mono text-slate-400">Live Telemetry</span>
        </div>

        <!-- 4-Stage Funnel Metrics -->
        <div class="grid grid-cols-2 gap-2">
          <div class="metric-card p-2 rounded-xl flex flex-col">
            <span class="text-[10px] text-slate-400">Lượt Xem (Views)</span>
            <span id="kpiImpressions" class="text-base font-black text-white">0</span>
          </div>
          <div class="metric-card p-2 rounded-xl flex flex-col">
            <span class="text-[10px] text-slate-400">Mở Giỏ Hàng</span>
            <span id="kpiCartOpens" class="text-base font-black text-sky-400">0</span>
          </div>
          <div class="metric-card p-2 rounded-xl flex flex-col">
            <span class="text-[10px] text-slate-400">Đơn Hàng (Paid)</span>
            <span id="kpiOrdersPaid" class="text-base font-black text-emerald-400">0</span>
          </div>
          <div class="metric-card p-2 rounded-xl flex flex-col">
            <span class="text-[10px] text-slate-400">Doanh Thu (GMV)</span>
            <span id="kpiRevenue" class="text-base font-black text-brand-400">0đ</span>
          </div>
        </div>

        <!-- REAL TIKTOK LIVE CONNECTOR -->
        <div class="pt-2 border-t border-dark-800 flex flex-col gap-1.5">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-1">
              <i class="fa-brands fa-tiktok text-pink-400 text-xs"></i>
              <span class="text-[10px] font-bold uppercase tracking-wider text-slate-300">Kết Nối TikTok Live Thật</span>
            </div>
            <span id="tiktokStatusBadge" class="text-[9px] font-bold text-slate-500">Chưa kết nối</span>
          </div>
          <div class="flex gap-1.5">
            <input id="txtTikTokUsername" type="text" placeholder="@ten_kenh_tiktok" class="flex-1 px-2.5 py-1 bg-dark-950 border border-dark-700 text-slate-200 text-xs rounded-xl focus:border-brand-500 focus:outline-none placeholder:text-slate-600 font-mono">
            <button id="btnTikTokConnect" onclick="toggleTikTokLiveConnect()" class="py-1 px-3 bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-500 hover:to-rose-500 text-white text-xs font-bold rounded-xl flex items-center gap-1 transition">
              <i class="fa-solid fa-tower-broadcast text-[10px]"></i> <span>Kết Nối</span>
            </button>
          </div>
        </div>

        <!-- Simulator Injection Controls -->
        <div class="pt-1.5 border-t border-dark-800 flex flex-col gap-1">
          <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Giả Lập Tín Hiệu Live (Offline Test)</span>
          <div class="grid grid-cols-3 gap-1.5">
            <button onclick="injectSimulatedComment('size', this)" class="py-1 px-1.5 bg-dark-800 hover:bg-dark-750 text-slate-300 text-[10px] font-medium rounded-lg transition">
              💬 Hỏi Size
            </button>
            <button onclick="injectSimulatedComment('price', this)" class="py-1 px-1.5 bg-dark-800 hover:bg-dark-750 text-slate-300 text-[10px] font-medium rounded-lg transition">
              💬 Chê Giá
            </button>
            <button onclick="injectSimulatedOrder(this)" class="py-1 px-1.5 bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 text-[10px] font-bold rounded-lg border border-emerald-500/30 transition">
              🛒 Mua Hàng
            </button>
          </div>
        </div>
      </div>

      <!-- Real-time In-Stream Signal, AI Speech & System Activity Diary -->
      <div class="card-panel rounded-2xl p-3.5 flex flex-col gap-2 flex-1">
        <div class="flex items-center justify-between pb-1.5 border-b border-dark-800">
          <div class="flex items-center gap-1.5">
            <i class="fa-solid fa-clock-rotate-left text-purple-400 text-xs"></i>
            <span class="font-bold text-xs uppercase tracking-wider text-slate-200">Nhật Ký Tương Tác & Hệ Thống</span>
          </div>
          <!-- Tab selector -->
          <div class="flex items-center bg-dark-950 p-0.5 rounded-lg border border-dark-750 text-[10px] font-bold">
            <button onclick="switchDiaryTab('chat')" id="tabDiaryChat" class="px-2 py-0.5 rounded bg-brand-500 text-dark-950 transition">
              💬 Tương Tác
            </button>
            <button onclick="switchDiaryTab('system')" id="tabDiarySystem" class="px-2 py-0.5 rounded text-slate-400 hover:text-slate-200 transition">
              📜 Thao Tác Shop & AI
            </button>
          </div>
        </div>

        <!-- Tab 1: Chat Stream Log -->
        <div id="liveChatLog" class="flex flex-col gap-1.5 overflow-y-auto max-h-[240px] pr-1 font-sans text-xs">
          <div class="p-2 rounded-xl bg-dark-950 border border-dark-800 flex flex-col gap-0.5">
            <div class="flex items-center justify-between text-slate-400 text-[10px]">
              <strong class="text-sky-400">Minh Tuấn</strong>
              <span>Vừa xong</span>
            </div>
            <p class="text-slate-200 font-medium text-[11px]">Em vừa chốt 1 áo size L nha shop</p>
            <div class="mt-0.5 p-1.5 rounded-lg bg-purple-950/40 border border-purple-800/40 text-purple-200 text-[10px]">
              🤖 <strong>AI Phản Hồi:</strong> Dạ em cảm ơn bác Minh Tuấn đã ủng hộ shop nha! Shop sẽ gói hàng gửi đi ngay ạ!
            </div>
          </div>
        </div>

        <!-- Tab 2: System Activity Diary Log (Chủ Shop Click & Hệ Thống Phản Hồi) -->
        <div id="systemActivityDiaryLog" class="hidden flex-col gap-1.5 overflow-y-auto max-h-[240px] pr-1 font-sans text-xs">
          <!-- Dynamic Items inserted by JS -->
        </div>
      </div>

    </div>

  </main>

  <!-- Client Logic -->
  <script src="mc_renderer.js?v=11.0"></script>
  <script src="video_store.js?v=11.0"></script>
  <script src="layout_resolver.js?v=11.0"></script>
  <script src="mc_speech.js?v=11.0"></script>
  <script src="app.js?v=11.0"></script>

  <!-- ================================================================ -->
  <!-- MODAL: HƯỚNG DẪN KẾT NỐI OBS -> TIKTOK LIVE STUDIO                 -->
  <!-- ================================================================ -->
  <div id="tiktokConnectModal" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4" style="background:rgba(0,0,0,0.8);backdrop-filter:blur(8px)">
    <div class="bg-dark-900 border border-sky-500/50 rounded-3xl p-6 lg:p-8 max-w-lg w-full shadow-2xl flex flex-col gap-5 text-slate-100">
      
      <!-- Header -->
      <div class="flex items-center justify-between border-b border-dark-800 pb-3">
        <div class="flex items-center gap-2.5">
          <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-dark-950 font-black shadow-lg shadow-emerald-500/20">
            <i class="fa-solid fa-satellite-dish text-base"></i>
          </div>
          <div>
            <h2 class="text-sm lg:text-base font-black text-white">Đã Tạo Đường Dẫn Live Lên OBS & TikTok</h2>
            <p class="text-[11px] text-emerald-400 font-semibold">Phòng Live S-Live đã nạp video & kịch bản sẵn sàng!</p>
          </div>
        </div>
        <button onclick="closeTikTokConnectModal()" class="w-7 h-7 rounded-full bg-dark-800 hover:bg-dark-700 text-slate-400 hover:text-white flex items-center justify-center transition">
          <i class="fa-solid fa-xmark text-xs"></i>
        </button>
      </div>

      <!-- 2-Step Connection Guide -->
      <div class="flex flex-col gap-3.5 text-xs">
        
        <!-- Step 1: OBS Studio -->
        <div class="p-3.5 rounded-2xl bg-dark-950 border border-dark-800 space-y-2">
          <div class="flex items-center justify-between">
            <span class="font-extrabold text-sky-400 flex items-center gap-1.5">
              <i class="fa-solid fa-tv"></i> BƯỚC 1: ĐƯỜNG DẪN VIDEO LÊN OBS STUDIO
            </span>
            <span class="text-[10px] text-emerald-400 font-mono font-bold">Tự Động 9:16</span>
          </div>
          <p class="text-slate-300 text-[11px] leading-relaxed">
            Hệ thống đã tự động cấu hình Scene <strong>SCMD_Auto_Live (1080x1920)</strong> trong OBS Studio. Bạn chỉ cần mở OBS lên hoặc copy link Browser Source bên dưới:
          </p>
          <div class="flex items-center gap-2">
            <input type="text" readonly value="http://localhost:8000/mc-overlay.html" class="flex-1 bg-dark-900 border border-dark-750 rounded-xl px-3 py-1.5 text-xs text-sky-300 font-mono select-all">
            <button id="btnCopyOverlayUrl" onclick="copyOverlayUrl()" class="px-3 py-1.5 bg-sky-600 hover:bg-sky-500 text-white font-bold rounded-xl text-xs flex items-center gap-1 shadow transition">
              <i class="fa-solid fa-copy"></i> Copy Link Overlay
            </button>
          </div>
        </div>

        <!-- Step 2: TikTok Live Studio -->
        <div class="p-3.5 rounded-2xl bg-dark-950 border border-pink-500/30 space-y-2">
          <div class="flex items-center justify-between">
            <span class="font-extrabold text-pink-400 flex items-center gap-1.5">
              <i class="fa-brands fa-tiktok"></i> BƯỚC 2: PHÁT LÊN TIKTOK LIVE STUDIO
            </span>
            <span class="text-[10px] text-pink-300 font-mono font-bold">1-Click Cam Ảo</span>
          </div>
          <div class="space-y-1.5 text-slate-300 text-[11px] leading-relaxed">
            <div class="flex items-start gap-2">
              <span class="w-4 h-4 rounded-full bg-pink-500/20 text-pink-400 font-bold flex items-center justify-center shrink-0 text-[10px]">1</span>
              <span>Trong phần mềm <strong>OBS Studio</strong>, bấm nút <strong>"Start Virtual Camera" (Khởi động Camera ảo)</strong> ở góc dưới bên phải.</span>
            </div>
            <div class="flex items-start gap-2">
              <span class="w-4 h-4 rounded-full bg-pink-500/20 text-pink-400 font-bold flex items-center justify-center shrink-0 text-[10px]">2</span>
              <span>Mở <strong>TikTok Live Studio</strong> &rarr; Bấm <strong>Thêm Nguồn (Add Source)</strong> &rarr; Chọn <strong>Camera</strong> &rarr; Chọn nguồn <strong>"OBS Virtual Camera"</strong>!</span>
            </div>
          </div>
        </div>

      </div>

      <!-- Action Button -->
      <button onclick="closeTikTokConnectModal()" class="w-full py-3 bg-gradient-to-r from-emerald-500 via-brand-500 to-teal-400 text-dark-950 font-black rounded-2xl shadow-xl shadow-emerald-500/20 text-xs flex items-center justify-center gap-2 hover:opacity-95 transition">
        <i class="fa-solid fa-circle-check"></i>
        <span>ĐÃ HIỂU & BẮT ĐẦU PHÁT LIVE NGAY</span>
      </button>

    </div>
  </div>

</body>
</html>

```


======================================================================
### FILE: `ui/layout_resolver.js` (244 lines)
======================================================================

```javascript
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

```


======================================================================
### FILE: `ui/mc-overlay.html` (997 lines)
======================================================================

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SCMD Auto Live - 5-Layer AI Live Director Compositor (v5.0 Pro)</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        html, body {
            background: transparent;
            overflow: hidden;
            width: 100vw;
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            color: #FFFFFF;
            -webkit-font-smoothing: antialiased;
        }

        /* 9:16 Vertical Broadcast Container (Native Clean 1080x1920 Pro Output) */
        .live-compositor-viewport {
            position: relative;
            width: 100vw;
            height: 100vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            background: transparent;
        }

        /* =========================================================
           LAYER 1: CLEAN LIVE VIDEO (MC Central Focus 65-75%)
           ========================================================= */
        .layer-video {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            z-index: 10;
            overflow: hidden;
            background: #000000;
        }

        video#overlay-live-video {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        /* Floating PIP Corner Video */
        .pip-container {
            position: absolute;
            top: 140px;
            right: 16px;
            width: 120px;
            aspect-ratio: 9/16;
            border-radius: 12px;
            overflow: hidden;
            border: 2px solid #38BDF8;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.85);
            background: #000;
            z-index: 35;
            display: none;
        }
        .pip-container video {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        /* =========================================================
           LAYER 2: LIVE BRAND & STATUS INDICATOR (Minimalist)
           ========================================================= */
        .layer-brand {
            position: absolute;
            top: 20px;
            left: 16px;
            right: 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            z-index: 30;
            pointer-events: none;
        }

        .brand-status-badge {
            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.35);
            backdrop-filter: blur(12px);
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.4px;
            display: flex;
            align-items: center;
            gap: 7px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.6);
        }

        .live-pulse-dot {
            width: 7px;
            height: 7px;
            background: #10B981;
            border-radius: 50%;
            box-shadow: 0 0 8px #10B981;
            animation: pulse-live 1.6s infinite;
        }

        @keyframes pulse-live {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.4); opacity: 0.6; }
        }

        .category-pill {
            background: rgba(15, 23, 42, 0.75);
            border: 1px solid rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(8px);
            padding: 4px 10px;
            border-radius: 16px;
            font-size: 10px;
            font-weight: 700;
            color: #FBBF24;
        }

        /* =========================================================
           LAYER 3: AI CO-HOST MASCOT (TikTok Safe-Zone Y: 350px - 680px)
           ========================================================= */
        .layer-mascot {
            position: absolute;
            z-index: 30;
            display: flex;
            justify-content: center;
            align-items: center;
            transition: all 0.75s cubic-bezier(0.34, 1.56, 0.64, 1);
            pointer-events: none;
        }

        .layer-mascot canvas {
            width: 100% !important;
            height: 100% !important;
            object-fit: contain;
            display: block !important;
            filter: drop-shadow(0 12px 28px rgba(0, 0, 0, 0.7));
        }

        /* Non-Intrusive Mascot Anchors in Mid-Screen Safe-Zone (Responsive % Viewport) */
        .layer-mascot.pos-mid-right,
        .layer-mascot.pos-bottom-right {
            width: 32%;
            aspect-ratio: 7/10;
            top: 40%;
            right: 4%;
            left: auto;
            bottom: auto;
            transform: translate3d(0, 0, 0) scale(1);
        }

        .layer-mascot.pos-mid-left,
        .layer-mascot.pos-bottom-left {
            width: 32%;
            aspect-ratio: 7/10;
            top: 40%;
            left: 4%;
            right: auto;
            bottom: auto;
            transform: translate3d(0, 0, 0) scale(1);
        }

        .layer-mascot.pos-pip-top-right {
            width: 25%;
            aspect-ratio: 7/10;
            top: 15%;
            right: 4%;
            bottom: auto;
            left: auto;
            transform: translate3d(0, 0, 0) scale(0.95);
        }

        .layer-mascot.pos-mid-center,
        .layer-mascot.pos-center {
            width: 34%;
            aspect-ratio: 7/10;
            top: 38%;
            left: 33%;
            right: auto;
            bottom: auto;
            transform: translate3d(0, 0, 0) scale(1);
        }

        /* Mascot Reaction Scaling Bursts */
        .layer-mascot.reaction-burst {
            transform: translate3d(0, 0, 0) scale(1.18);
            transition: transform 0.25s ease-out;
        }

        .floating-hover {
            animation: mascot-hover 4.2s ease-in-out infinite alternate;
        }

        @keyframes mascot-hover {
            0% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-10px) rotate(0.4deg); }
            100% { transform: translateY(0px) rotate(0deg); }
        }

        /* =========================================================
           LAYER 2 / LAYER 4: COMMERCE PRODUCT CARD (TikTok Safe-Zone: Top-Right)
           ========================================================= */
        .layer-commerce {
            position: absolute;
            inset: 0;
            z-index: 40;
            pointer-events: none;
        }

        /* Fixed Product Card in TikTok Safe-Zone Top-Right (Responsive % Viewport) */
        .live-product-card {
            position: absolute;
            top: 9%;
            right: 4%;
            left: auto;
            bottom: auto;
            max-width: 65%;
            transition: all 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            pointer-events: auto;
            z-index: 40;
        }

        /* State A: Dormant Mini Pill */
        .live-product-card.pin-state-dormant {
            background: rgba(15, 23, 42, 0.90);
            border: 1px solid rgba(56, 189, 248, 0.4);
            border-radius: 20px;
            padding: 6px 12px;
            display: flex;
            align-items: center;
            gap: 8px;
            backdrop-filter: blur(12px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.6);
        }
        .live-product-card.pin-state-dormant .pin-expanded-body {
            display: none;
        }
        .live-product-card.pin-state-dormant .pin-dormant-pill {
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .dormant-icon { font-size: 14px; }
        .dormant-name { font-size: 11px; font-weight: 700; color: #FFFFFF; max-width: 110px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .dormant-price { font-size: 12px; font-weight: 900; color: #FE2C55; }

        /* State B: Highlight Expanded Card */
        .live-product-card.pin-state-highlight {
            width: 270px;
            background: rgba(15, 23, 42, 0.95);
            border: 1.5px solid #38BDF8;
            border-radius: 14px;
            padding: 10px;
            backdrop-filter: blur(16px);
            box-shadow: 0 14px 35px rgba(0, 0, 0, 0.75);
        }
        .live-product-card.pin-state-highlight .pin-dormant-pill { display: none; }
        .live-product-card.pin-state-highlight .pin-expanded-body { display: flex; gap: 10px; align-items: center; }

        /* State C: Urgency / Flash Sale */
        .live-product-card.pin-state-urgency {
            width: 270px;
            background: rgba(15, 23, 42, 0.96);
            border: 2px solid #FE2C55;
            border-radius: 14px;
            padding: 10px;
            backdrop-filter: blur(16px);
            box-shadow: 0 14px 35px rgba(254, 44, 85, 0.45);
            animation: urgency-pulse 1.8s infinite;
        }
        .live-product-card.pin-state-urgency .pin-dormant-pill { display: none; }
        .live-product-card.pin-state-urgency .pin-expanded-body { display: flex; gap: 10px; align-items: center; }

        @keyframes urgency-pulse {
            0%, 100% { box-shadow: 0 0 15px rgba(254, 44, 85, 0.4); }
            50% { box-shadow: 0 0 25px rgba(254, 44, 85, 0.75); }
        }

        .pin-thumbnail-box {
            position: relative;
            width: 58px;
            height: 58px;
            border-radius: 10px;
            overflow: hidden;
            flex-shrink: 0;
            background: #1E293B;
            border: 1px solid rgba(255,255,255,0.12);
        }
        .pin-thumbnail-box img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        .pin-badge-order {
            position: absolute;
            top: 2px;
            left: 2px;
            background: #FE2C55;
            color: #FFFFFF;
            font-size: 9px;
            font-weight: 900;
            padding: 1px 4px;
            border-radius: 4px;
        }

        .pin-info-box {
            display: flex;
            flex-direction: column;
            gap: 2px;
            flex: 1;
            min-width: 0;
        }
        .pin-header-tag {
            font-size: 9px;
            font-weight: 800;
            color: #FBBF24;
            letter-spacing: 0.3px;
        }
        .pin-title {
            color: #FFFFFF;
            font-size: 12px;
            font-weight: 700;
            line-height: 1.2;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .pin-price-row {
            display: flex;
            align-items: baseline;
            gap: 6px;
        }
        .pin-live-price {
            color: #FE2C55;
            font-size: 15px;
            font-weight: 900;
        }
        .pin-base-price {
            color: #94A3B8;
            font-size: 10px;
            text-decoration: line-through;
            font-weight: 600;
        }
        .pin-action-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-top: 2px;
        }
        .pin-stock-tag {
            color: #38BDF8;
            font-size: 9px;
            font-weight: 700;
        }
        .pin-cta-btn {
            background: linear-gradient(135deg, #FE2C55 0%, #FF0050 100%);
            border: none;
            color: #FFFFFF;
            font-size: 9px;
            font-weight: 800;
            padding: 3px 8px;
            border-radius: 8px;
            cursor: pointer;
        }

        /* Conversation Bubbles (Max 2 Bubbles, TTL 4s) */
        .conversation-container {
            position: absolute;
            bottom: 215px;
            left: 14px;
            display: flex;
            flex-direction: column;
            gap: 6px;
            max-width: 260px;
            z-index: 45;
            pointer-events: none;
        }

        .chat-bubble {
            padding: 7px 12px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
            line-height: 1.35;
            backdrop-filter: blur(12px);
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.55);
            opacity: 0;
            transform: translateY(8px);
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .chat-bubble.active {
            opacity: 1;
            transform: translateY(0);
        }

        .user-bubble {
            background: rgba(15, 23, 42, 0.90);
            border: 1px solid rgba(255, 255, 255, 0.2);
            color: #F8FAFC;
        }
        .ai-bubble {
            background: rgba(14, 116, 144, 0.92);
            border: 1px solid #38BDF8;
            color: #FFFFFF;
        }
        .chat-sender {
            display: block;
            font-size: 9px;
            font-weight: 800;
            color: #38BDF8;
            margin-bottom: 1px;
        }

        /* Smart AI Speech Subtitle (Bottom Safe Zone) */
        .bottom-speech-bar {
            position: absolute;
            bottom: 20px;
            left: 14px;
            right: 14px;
            display: flex;
            flex-direction: column;
            gap: 6px;
            z-index: 42;
            pointer-events: none;
        }
        .speech-bubble {
            background: rgba(15, 23, 42, 0.92);
            border: 1.5px solid #38BDF8;
            color: #FFFFFF;
            padding: 10px 14px;
            border-radius: 14px;
            font-size: 13px;
            font-weight: 700;
            line-height: 1.35;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.65);
            opacity: 0;
            transform: translateY(8px);
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            backdrop-filter: blur(12px);
        }
        .speech-bubble.active {
            opacity: 1;
            transform: translateY(0);
        }

        /* =========================================================
           LAYER 5: FX & CELEBRATION ALERTS
           ========================================================= */
        .celebration-toast {
            position: absolute;
            top: 65px;
            left: 16px;
            right: 16px;
            background: linear-gradient(135deg, #FF007A 0%, #7928CA 100%);
            color: #FFFFFF;
            padding: 10px 16px;
            border-radius: 12px;
            font-size: 13px;
            font-weight: 900;
            text-align: center;
            box-shadow: 0 8px 30px rgba(255, 0, 122, 0.65);
            z-index: 50;
            opacity: 0;
            transform: translateY(-16px) scale(0.95);
            transition: all 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            pointer-events: none;
        }
        .celebration-toast.show {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    </style>
</head>
<body>
    <div class="live-compositor-viewport" id="compositorViewport">
        
        <!-- LAYER 1: VIDEO CANVAS (Product Footage / Cinematic B-Roll) -->
        <div class="video-container" id="videoLayer">
            <video id="overlay-live-video" loop playsinline autoplay></video>
        </div>

        <!-- LAYER 1.5: PIP VIDEO CONTAINER (Picture-in-Picture Mode) -->
        <div class="pip-container hidden" id="overlay-pip-container">
            <video id="overlay-pip-video" loop playsinline autoplay></video>
        </div>

        <!-- LAYER 2: BRAND & LIVE STATUS -->
        <div class="layer-brand">
            <div class="brand-status-badge">
                <span class="live-pulse-dot"></span>
                <span id="liveBrandTitle">LIVE · AI HOST · SCMD AUTO LIVE</span>
            </div>
            <div class="category-pill" id="liveCategoryTag">🔥 TOP 1 SẮC ĐẸP</div>
        </div>

        <!-- LAYER 3: AI CO-HOST MASCOT -->
        <div id="mc-floating-wrapper" class="layer-mascot pos-bottom-right floating-hover">
            <canvas id="mc-chroma-canvas" width="600" height="900" style="display: none;"></canvas>
            <canvas id="mc-canvas" width="600" height="900" style="display: block !important; width: 100%; height: 100%; object-fit: contain;"></canvas>
        </div>

        <!-- LAYER 4: COMMERCE & CONVERSATION (Attention Budget Driven) -->
        <div class="layer-commerce">
            
            <!-- 3-State Product Card -->
            <div class="live-product-card pin-state-dormant" id="overlayPinCard">
                <!-- State A: Dormant Mini Pill -->
                <div class="pin-dormant-pill">
                    <span class="dormant-icon">🛍️</span>
                    <span class="dormant-name" id="dormantTitle">Áo Polo Cao Cấp</span>
                    <span class="dormant-price" id="dormantPrice">194.000đ</span>
                </div>
                <!-- State B & C: Expanded Highlight / Urgency Body -->
                <div class="pin-expanded-body">
                    <div class="pin-thumbnail-box">
                        <span class="pin-badge-order">#1</span>
                        <img id="pinImg" src="/assets/images/polo.jpg" alt="Product" onerror="this.onerror=null; this.src='data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'100\' height=\'100\' viewBox=\'0 0 100 100\'><rect width=\'100\' height=\'100\' fill=\'%231a243b\'/><text x=\'50\' y=\'55\' fill=\'%2310b981\' font-size=\'40\' text-anchor=\'middle\' dominant-baseline=\'middle\'>🛍️</text></svg>';">
                    </div>
                    <div class="pin-info-box">
                        <div class="pin-header-tag" id="pinHeaderTag">🔥 ĐANG GIỚI THIỆU</div>
                        <div class="pin-title" id="pinTitle">Áo Polo Thể Thao Cao Cấp</div>
                        <div class="pin-price-row">
                            <span class="pin-live-price" id="pinLivePrice">194.000đ</span>
                            <span class="pin-base-price" id="pinBasePrice">299.000đ</span>
                        </div>
                        <div class="pin-action-row">
                            <div class="pin-stock-tag" id="pinStockTag">⚡ CÒN 15 CHIẾC</div>
                            <button class="pin-cta-btn">MUA NGAY 🛍️</button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Conversation Layer (Max 2 Bubbles with TTL 4s) -->
            <div class="conversation-container" id="conversationContainer">
                <div class="chat-bubble user-bubble" id="userChatBubble">
                    <span class="chat-sender" id="userChatSender">👩 Khách hàng</span>
                    <span class="chat-text" id="userChatText">Sản phẩm này còn size không shop?</span>
                </div>
                <div class="chat-bubble ai-bubble" id="aiChatBubble">
                    <span class="chat-sender">🤖 SCMD AI HOST</span>
                    <span class="chat-text" id="aiChatText">Dạ còn sẵn size nha anh/chị ơi!</span>
                </div>
            </div>

            <!-- Bottom Subtitle Bar -->
            <div class="bottom-speech-bar">
                <div class="speech-bubble" id="mc-speech-bubble">Dạ em chào quý anh chị đang xem livestream ạ!</div>
            </div>
        </div>

        <!-- LAYER 5: FX & CELEBRATIONS -->
        <div class="celebration-toast" id="mcCelebration">🎉 VỪA CÓ ĐƠN HÀNG MỚI! CẢM ƠN QUÝ KHÁCH ĐÃ ỦNG HỘ!</div>

    </div>

    <script src="chroma_avatar.js?v=11.0"></script>
    <script src="mc_renderer.js?v=11.0"></script>
    <script src="video_store.js?v=11.0"></script>
    <script src="layout_resolver.js?v=11.0"></script>
    <script src="mc_speech.js?v=11.0"></script>
    <script>
        // [BẢO MẬT] URL Token Sanitizer & Runtime Authentication Preservation
        function initAuthSecurity() {
            try {
                const urlParams = new URLSearchParams(window.location.search);
                const token = urlParams.get('token');
                if (token) {
                    window.__SCMD_AUTH_TOKEN__ = token;
                    try { sessionStorage.setItem('__SCMD_AUTH_TOKEN__', token); } catch(e) {}
                    urlParams.delete('token');
                    const cleanQuery = urlParams.toString() ? '?' + urlParams.toString() : '';
                    const cleanUrl = window.location.pathname + cleanQuery + window.location.hash;
                    window.history.replaceState(null, '', cleanUrl);
                } else {
                    try {
                        const saved = sessionStorage.getItem('__SCMD_AUTH_TOKEN__');
                        if (saved) window.__SCMD_AUTH_TOKEN__ = saved;
                    } catch(e) {}
                }
            } catch(e) {}
        }
        initAuthSecurity();

        // [BẢO MẬT] Tự động đính kèm X-SCMD-Token vào mọi request nếu có
        const _originalFetch = window.fetch;
        window.fetch = function (url, options = {}) {
            options = options || {};
            const token = window.__SCMD_AUTH_TOKEN__ || (new URLSearchParams(window.location.search)).get('token');
            if (token) {
                if (options.headers instanceof Headers) {
                    if (!options.headers.has('X-SCMD-Token')) {
                        options.headers.set('X-SCMD-Token', token);
                    }
                } else {
                    options.headers = Object.assign({}, options.headers, { 'X-SCMD-Token': token });
                }
            }
            return _originalFetch(url, options);
        };

        // DOM Elements
        const mcWrapper = document.getElementById('mc-floating-wrapper');
        const chromaCanvas = document.getElementById('mc-chroma-canvas');
        const canvas = document.getElementById('mc-canvas');
        const overlayVideo = document.getElementById('overlay-live-video');
        const pipContainer = document.getElementById('overlay-pip-container');
        const pipVideo = document.getElementById('overlay-pip-video');
        const bubble = document.getElementById('mc-speech-bubble');
        const celebrationToast = document.getElementById('mcCelebration');
        
        // Product Card Elements
        const pinCard = document.getElementById('overlayPinCard');
        const dormantTitle = document.getElementById('dormantTitle');
        const dormantPrice = document.getElementById('dormantPrice');
        const pinHeaderTag = document.getElementById('pinHeaderTag');
        const pinTitle = document.getElementById('pinTitle');
        const pinLivePrice = document.getElementById('pinLivePrice');
        const pinBasePrice = document.getElementById('pinBasePrice');
        const pinStockTag = document.getElementById('pinStockTag');
        const pinImg = document.getElementById('pinImg');

        // Conversation Bubbles
        const userBubble = document.getElementById('userChatBubble');
        const userSender = document.getElementById('userChatSender');
        const userText = document.getElementById('userChatText');
        const aiBubble = document.getElementById('aiChatBubble');
        const aiText = document.getElementById('aiChatText');

        // Initialize 3D Mascot AI Co-Host with Autonomous Safe-Zone Roaming
        const mc = new VirtualMCRenderer(canvas);
        window.__activeMCRenderer = mc;
        mc.wrapperEl = mcWrapper;
        mc.start();

        const chromaAvatar = (typeof ChromaAvatarPlayer !== 'undefined' && chromaCanvas) ? new ChromaAvatarPlayer(chromaCanvas) : null;

        // Canvas is the active, 100% clean vector 3D layer (Zero Green Noise, Real-Time Dynamic)
        canvas.style.display = 'block';
        if (chromaCanvas) chromaCanvas.style.display = 'none';

        // Enforce Iframe Mute & Single-Leader Policy
        const isIframePreview = (typeof window !== 'undefined') && (
            (window.self !== window.top) || 
            (new URLSearchParams(window.location.search).get('preview') === '1') ||
            (new URLSearchParams(window.location.search).get('iframe') === '1')
        );

        if (isIframePreview) {
            if (overlayVideo) { overlayVideo.muted = true; overlayVideo.volume = 0.0; }
            if (pipVideo) { pipVideo.muted = true; pipVideo.volume = 0.0; }
            if (typeof LiveSpeechEngine !== 'undefined') {
                LiveSpeechEngine.getInstance().mute();
            }
        }

        let localVideoBlobs = {};

        async function initVideos() {
            if (typeof getAllVideos === 'function') {
                try {
                    const all = await getAllVideos();
                    Object.keys(all).forEach(k => {
                        const item = all[k];
                        if (item && item.blob) {
                            localVideoBlobs[k] = {
                                url: URL.createObjectURL(item.blob),
                                layout: item.meta?.layout || 'FULL_SCREEN',
                                name: item.meta?.name
                            };
                        }
                    });
                } catch (e) {
                    console.warn('[Compositor] IndexedDB video load failed:', e);
                }
            }
        }

        // Attention-Budget Driven Product Card State Engine (TikTok Safe-Zone Layer 2)
        function updateProductCardState(state) {
            if (!pinCard) return;

            // Resolve product from pinned_product, or fallback to current_product_id / product_queue
            const queue = state.product_queue || [];
            let p = state.pinned_product;
            if (!p && state.current_product_id && queue.length > 0) {
                p = queue.find(x => x.product_id === state.current_product_id);
            }
            if (!p && queue.length > 0) {
                p = queue[0];
            }

            if (!p) {
                pinCard.style.display = 'none';
                return;
            }
            pinCard.style.display = 'block';

            // Sync Data
            const pName = p.name || 'Sản phẩm Hot';
            const livePriceStr = `${(p.price_vnd || p.price || 0).toLocaleString('vi-VN')}đ`;
            const basePriceStr = `${(p.base_price_vnd || p.base_price || 0).toLocaleString('vi-VN')}đ`;
            const isFlash = p.is_flash_sale || (state.discount_percent > 0);
            const stockCount = (p.stock !== undefined && p.stock !== null) ? p.stock : 10;

            if (dormantTitle) dormantTitle.innerText = pName;
            if (dormantPrice) dormantPrice.innerText = livePriceStr;
            if (pinTitle) pinTitle.innerText = pName;
            if (pinLivePrice) pinLivePrice.innerText = livePriceStr;
            if (pinBasePrice) pinBasePrice.innerText = basePriceStr;
            if (pinStockTag) pinStockTag.innerText = isFlash ? `⚡ FLASH -${p.discount_percent || state.discount_percent || 35}% | Còn ${stockCount}` : `🔥 Còn ${stockCount} chiếc`;
            if (p.thumbnail_url && pinImg) pinImg.src = p.thumbnail_url;

            // Attention Budget State Selection & Studio Config Synchronization:
            let cfg = state.studio_config || {};
            try {
                const raw = localStorage.getItem('scmd_studio_custom_config');
                if (raw) {
                    const l = JSON.parse(raw);
                    cfg = {
                        shop_name: cfg.shop_name || l.layer2?.shopName,
                        shop_slogan: cfg.shop_slogan || l.layer2?.slogan,
                        category_tag: cfg.category_tag || l.layer2?.categoryTag,
                        card_display_mode: cfg.card_display_mode || l.layer2?.cardMode,
                        layer1_global_layout: cfg.layer1_global_layout || l.layer1?.globalLayout,
                        layer3_mc_enabled: cfg.layer3_mc_enabled !== undefined ? cfg.layer3_mc_enabled : l.layer3?.enabled,
                        layer3_mc_position: cfg.layer3_mc_position || l.layer3?.position,
                        layer3_ai_voice: cfg.layer3_ai_voice || l.layer3?.voiceId,
                        audio_bgm_track: cfg.audio_bgm_track || l.audio_bgm?.track,
                        audio_bgm_volume: cfg.audio_bgm_volume !== undefined ? cfg.audio_bgm_volume : l.audio_bgm?.volume,
                    };
                }
            } catch(e) {}

            if (cfg.category_tag && liveCategoryTag) {
                liveCategoryTag.innerText = cfg.category_tag;
            }
            const liveBrandTitleEl = document.getElementById('liveBrandTitle');
            if (cfg.shop_name && liveBrandTitleEl) {
                liveBrandTitleEl.innerText = `LIVE · ${cfg.shop_name.toUpperCase()}`;
            }

            const forcedCardMode = cfg.card_display_mode;
            if (forcedCardMode === 'URGENCY' || forcedCardMode === 'URGENCY_FLASH') {
                pinCard.className = 'live-product-card pin-state-urgency';
                if (pinHeaderTag) pinHeaderTag.innerText = '⚡ FLASH SALE GIỜ VÀNG';
            } else if (forcedCardMode === 'HIGHLIGHT' || forcedCardMode === 'EXPANDED_HIGHLIGHT') {
                pinCard.className = 'live-product-card pin-state-highlight';
                if (pinHeaderTag) pinHeaderTag.innerText = '🔥 ĐANG GIỚI THIỆU';
            } else if (forcedCardMode === 'DORMANT' || forcedCardMode === 'MINI_DORMANT') {
                pinCard.className = 'live-product-card pin-state-dormant';
            } else {
                const scene = state.current_scene || 'NORMAL_LIVE';
                if (scene === 'PROMOTION' || isFlash) {
                    pinCard.className = 'live-product-card pin-state-urgency';
                    if (pinHeaderTag) pinHeaderTag.innerText = '⚡ FLASH SALE GIỜ VÀNG';
                } else if (scene === 'PRODUCT_SHOWCASE' || state.current_segment_title?.includes('Cận Cảnh') || state.current_segment_title?.includes('Mặc Thử')) {
                    pinCard.className = 'live-product-card pin-state-highlight';
                    if (pinHeaderTag) pinHeaderTag.innerText = '🔥 ĐANG GIỚI THIỆU';
                } else {
                    pinCard.className = 'live-product-card pin-state-dormant';
                }
            }
        }

        // Conversation TTL Queue Engine (Max 2 Bubbles, 4s TTL)
        let chatTimer = null;
        function triggerConversationBubble(user, question, answer) {
            if (!userBubble || !aiBubble) return;

            userSender.innerText = `👩 ${user || 'Khách hàng'}`;
            userText.innerText = question || 'Shop ơi tư vấn giúp em với!';
            aiText.innerText = answer || 'Dạ vâng, shop đang có sẵn ưu đãi nha!';

            // AI Co-Host Reaction: Tilt head towards chat and set emotion to LISTENING
            mc.expression = 'LISTENING';
            mc.headTargetTilt = 0.12;
            mc.currentGesture = 'TALKING';

            setTimeout(() => {
                aiBubble.classList.add('active');
                aiBubble.style.display = 'block';
                if (answer && typeof LiveSpeechEngine !== 'undefined' && typeof LiveSpeechEngine.speak === 'function') {
                    LiveSpeechEngine.speak(answer, { interrupt: false });
                }
            }, 600);

            if (chatTimer) clearTimeout(chatTimer);
            chatTimer = setTimeout(() => {
                userBubble.classList.remove('active');
                aiBubble.classList.remove('active');
                mc.expression = 'NORMAL';
                mc.headTargetTilt = 0;
                mc.currentGesture = 'IDLE';
                setTimeout(() => {
                    userBubble.style.display = 'none';
                    aiBubble.style.display = 'none';
                }, 300);
            }, 4200);
        }

        // Send Telemetry Frame ACK
        function sendTelemetryAck(productId) {
            try {
                fetch('/api/telemetry/frame_ack', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        status: 'PLAYING',
                        product_id: productId || 'GLOBAL',
                        timestamp: Date.now()
                    })
                }).catch(() => {});
            } catch(e) {}
        }

        // Master 5-Layer Compositor Application
        function renderOverlay(state) {
            if (mc && typeof mc.updateState === 'function') {
                try { mc.updateState(state); } catch(e) {}
            }
            if (typeof chromaAvatar !== 'undefined' && chromaAvatar && typeof chromaAvatar.updateState === 'function') {
                try { chromaAvatar.updateState(state); } catch(e) {}
            }

            // Apply Layout & Safe Zones via LiveLayoutEngine
            try {
                LiveLayoutEngine.apply({
                    mcWrapper: mcWrapper,
                    canvasEl: canvas,
                    videoEl: overlayVideo,
                    pipContainer: pipContainer,
                    pipVideoEl: pipVideo,
                    bubbleEl: bubble,
                    tagEl: null
                }, state, localVideoBlobs, { forceVideoMode: true });

                // Studio Config Override for MC Visibility & Position
                let mcCfg = state.studio_config || {};
                try {
                    const raw = localStorage.getItem('scmd_studio_custom_config');
                    if (raw) {
                        const l = JSON.parse(raw);
                        mcCfg = {
                            layer3_mc_enabled: mcCfg.layer3_mc_enabled !== undefined ? mcCfg.layer3_mc_enabled : l.layer3?.enabled,
                            layer3_mc_position: mcCfg.layer3_mc_position || l.layer3?.position,
                        };
                    }
                } catch(e) {}

                if (mcWrapper) {
                    if (mcCfg.layer3_mc_enabled === false) {
                        mcWrapper.style.display = 'none';
                    } else {
                        mcWrapper.style.display = 'flex';
                        const pos = mcCfg.layer3_mc_position || 'AUTO_ROAM';
                        if (pos === 'AUTO_ROAM') {
                            if (mc && typeof mc.setRoamMode === 'function') mc.setRoamMode(true);
                            mcWrapper.className = 'layer-mascot mc-floating-wrapper pos-mid-right pos-bottom-right floating-hover';
                        } else if (pos === 'MID_LEFT' || pos === 'BOTTOM_LEFT') {
                            if (mc && typeof mc.setRoamMode === 'function') mc.setRoamMode(false);
                            mcWrapper.className = 'layer-mascot mc-floating-wrapper pos-mid-left pos-bottom-left floating-hover';
                        } else if (pos === 'MID_CENTER' || pos === 'CENTER') {
                            if (mc && typeof mc.setRoamMode === 'function') mc.setRoamMode(false);
                            mcWrapper.className = 'layer-mascot mc-floating-wrapper pos-mid-center pos-center floating-hover';
                        } else {
                            if (mc && typeof mc.setRoamMode === 'function') mc.setRoamMode(false);
                            mcWrapper.className = 'layer-mascot mc-floating-wrapper pos-mid-right pos-bottom-right floating-hover';
                        }
                    }
                }
            } catch(e) {
                console.warn('[LiveLayoutEngine] apply error:', e);
            }

            // Update 3-State Product Card
            updateProductCardState(state);

            // Subtitle Display (Pure visual subtitle, no automatic speech loop)
            if (state.current_segment_script) {
                bubble.innerText = state.current_segment_script;
                bubble.classList.add('active');
            } else if (state.product_name && state.discount_percent) {
                bubble.innerText = `${state.product_name}: Ưu đãi giảm ${state.discount_percent}%, săn ngay nhé!`;
                bubble.classList.add('active');
            }

            // EVENT C: Order Celebration Trigger (Event-Driven Speech & Sounds)
            const isCelebrationState = (state.current_mc_action_type === 'CELEBRATE' || state.mc_state === 'CELEBRATING' || state.current_scene === 'SOCIAL_PROOF');
            const celebrationEventKey = state.current_mc_action_id || (state.last_order_id ? 'order_' + state.last_order_id : null);

            if (isCelebrationState && celebrationEventKey && window.__lastHandledCelebrateKey !== celebrationEventKey) {
                window.__lastHandledCelebrateKey = celebrationEventKey;
                celebrationToast.classList.add('show');
                if (mcWrapper) mcWrapper.classList.add('reaction-burst');
                const buyerName = state.last_buyer_name || state.buyer_name || 'Quý Khách';
                if (mc && typeof mc.triggerVictoryCelebration === 'function') {
                    mc.triggerVictoryCelebration(buyerName);
                } else if (mc && typeof mc.triggerCelebration === 'function') {
                    mc.triggerCelebration(buyerName);
                }
                if (typeof LiveSpeechEngine !== 'undefined') {
                    LiveSpeechEngine.playOrderCelebration();
                    LiveSpeechEngine.speak(`Dạ shop em xin chúc mừng và cảm ơn ${buyerName} vừa chốt đơn thành công siêu phẩm ạ!`, { interrupt: true });
                }
                setTimeout(() => {
                    celebrationToast.classList.remove('show');
                    if (mcWrapper) mcWrapper.classList.remove('reaction-burst');
                }, 3500);
            }

            // EVENT D: Flash Sale Deal Alert Trigger
            const isFlashSaleState = (state.current_scene === 'PROMOTION' || (state.pinned_product && state.pinned_product.is_flash_sale));
            const flashSaleKey = 'flash_' + (state.pinned_product?.product_id || state.current_product_id || 'active');

            if (isFlashSaleState && window.__lastHandledFlashKey !== flashSaleKey) {
                window.__lastHandledFlashKey = flashSaleKey;
                if (typeof LiveSpeechEngine !== 'undefined') {
                    LiveSpeechEngine.playDealAlert();
                }
            }

            // Telemetry ACK
            sendTelemetryAck(state.current_product_id);
        }

        // Adaptive State-Aware Polling Engine (BUG-10)
        let isOverlayPollInflight = false;
        let overlayPollTimer = null;
        let lastKnownLiveActive = false;

        function getOverlayAdaptivePollInterval() {
            const isVisible = document.visibilityState === 'visible';
            if (isVisible) {
                return lastKnownLiveActive ? 1000 : 2500;
            } else {
                return lastKnownLiveActive ? 5000 : 15000;
            }
        }

        function scheduleNextOverlayPoll(delayMs = null) {
            if (overlayPollTimer) clearTimeout(overlayPollTimer);
            const delay = delayMs !== null ? delayMs : getOverlayAdaptivePollInterval();
            overlayPollTimer = setTimeout(fetchStatePoll, delay);
        }

        async function fetchStatePoll() {
            if (isOverlayPollInflight) return;
            isOverlayPollInflight = true;
            try {
                const res = await fetch('/api/state');
                if (res.ok) {
                    const data = await res.json();
                    lastKnownLiveActive = (data.live_status === 'LIVE' || data.is_running === true);
                    renderOverlay(data);
                }
            } catch(e) {
            } finally {
                isOverlayPollInflight = false;
                scheduleNextOverlayPoll();
            }
        }

        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                fetchStatePoll();
            } else {
                scheduleNextOverlayPoll();
            }
        });

        window.addEventListener('storage', () => {
            fetchStatePoll();
        });

        // Startup Sequence: Immediate polling first (0ms latency), background IDB load
        fetchStatePoll();
        try {
            initVideos().catch(() => {});
        } catch(e) {}
    </script>
</body>
</html>

```


======================================================================
### FILE: `ui/mc_renderer.js` (1180 lines)
======================================================================

```javascript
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

```


======================================================================
### FILE: `ui/mc_speech.js` (630 lines)
======================================================================

```javascript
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

```


======================================================================
### FILE: `ui/studio.html` (830 lines)
======================================================================

```html
<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>SCMD AI Live Studio Pro — Chuẩn Bị & Khóa Kịch Bản Live Thương Mại</title>
  
  <!-- Tailwind CSS & FontAwesome Icons -->
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700;800&display=swap" rel="stylesheet">

  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          },
          colors: {
            brand: {
              400: '#38BDF8',
              500: '#0EA5E9',
              600: '#0284C7',
            },
            dark: {
              950: '#070A12',
              900: '#0B1120',
              850: '#111A2E',
              800: '#18243E',
              750: '#202E4E',
              700: '#2A3C64',
              600: '#475569'
            }
          }
        }
      }
    }
  </script>

  <style>
    body {
      background-color: #070A12;
      color: #F8FAFC;
    }
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #0B1120; }
    ::-webkit-scrollbar-thumb { background: #2A3C64; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #38BDF8; }
    .card-panel { 
      background: #0B1120; 
      border: 1px solid rgba(42, 60, 100, 0.6); 
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    }
    .dropzone-active { 
      border-color: #38BDF8 !important; 
      background: rgba(56, 189, 248, 0.12) !important; 
    }
    .glass-pill {
      background: rgba(17, 26, 46, 0.85);
      border: 1px solid rgba(56, 189, 248, 0.25);
      backdrop-filter: blur(12px);
    }
  </style>
</head>
<body class="min-h-screen flex flex-col font-sans selection:bg-brand-500 selection:text-white">

  <!-- ========================================================================= -->
  <!-- 1. TOP HEADER & STUDIO SUITE CONTROL BAR                                  -->
  <!-- ========================================================================= -->
  <header class="w-full bg-dark-900/95 border-b border-dark-800 px-4 lg:px-6 py-2.5 flex items-center justify-between sticky top-0 z-50 shadow-xl backdrop-blur-md">
    
    <div class="flex items-center gap-4">
      <a href="/" class="px-3 py-1.5 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 flex items-center gap-2 text-slate-300 transition-all text-xs font-bold shadow-sm">
        <i class="fa-solid fa-arrow-left"></i>
        <span>Về Phòng Live</span>
      </a>
      
      <div class="flex items-center gap-2.5">
        <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-500 to-indigo-600 flex items-center justify-center text-white font-black text-sm shadow-md">
          <i class="fa-solid fa-wand-magic-sparkles"></i>
        </div>
        <div>
          <div class="flex items-center gap-2">
            <h1 class="font-black text-sm tracking-tight text-white">SCMD PRE-LIVE STUDIO PRO</h1>
            <span class="text-[10px] font-extrabold uppercase tracking-wider bg-sky-500/15 text-sky-400 border border-sky-500/30 px-2 py-0.5 rounded-md font-mono">
              DIRECTOR V5.0
            </span>
          </div>
          <p class="text-[11px] text-slate-400 font-medium">Khóa nhân vật đại diện & Nạp Video Veo 3 chuẩn bị trước giờ phát sóng</p>
        </div>
      </div>
    </div>

    <!-- Quick Preset Pills in Header -->
    <div class="hidden xl:flex items-center gap-1.5 bg-dark-950 px-3 py-1 rounded-xl border border-dark-800">
      <span class="text-[11px] text-slate-400 font-bold mr-1">⚡ Mẫu Nhanh:</span>
      <button type="button" onclick="loadSamplePreset('polo')" class="px-2.5 py-1 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-sky-300 text-xs font-bold transition-all">
        👕 Áo Polo
      </button>
      <button type="button" onclick="loadSamplePreset('jacket')" class="px-2.5 py-1 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-emerald-300 text-xs font-bold transition-all">
        🧥 Áo Khoác Gió
      </button>
      <button type="button" onclick="loadSamplePreset('cosmetics')" class="px-2.5 py-1 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-pink-300 text-xs font-bold transition-all">
        💄 Son Môi
      </button>
      <button type="button" onclick="loadSamplePreset('headphone')" class="px-2.5 py-1 rounded-lg bg-dark-800 hover:bg-dark-750 border border-dark-700 text-amber-300 text-xs font-bold transition-all">
        🎧 Tai Nghe ANC
      </button>
    </div>

    <!-- Right Actions -->
    <div class="flex items-center gap-3">
      <button onclick="applyAllToLive()" class="px-5 py-2 rounded-xl bg-gradient-to-r from-brand-500 to-sky-400 hover:from-brand-400 hover:to-sky-300 text-dark-950 font-black text-xs shadow-lg transition-all flex items-center gap-2">
        <i class="fa-solid fa-rocket"></i>
        <span>ĐỒNG BỘ TOÀN BỘ VÀO PHÒNG LIVE</span>
      </button>
    </div>

  </header>

  <!-- ========================================================================= -->
  <!-- 2. MAIN 3-COLUMN WORKSPACE                                                -->
  <!-- ========================================================================= -->
  <main class="flex-1 max-w-[1800px] w-full mx-auto p-4 lg:p-5 grid grid-cols-1 lg:grid-cols-12 gap-5">

    <!-- CỘT 1 (3.5/12): BƯỚC 1 - THÔNG TIN SẢN PHẨM & KHÓA NHÂN VẬT ĐẠI DIỆN -->
    <section class="lg:col-span-4 flex flex-col gap-4">
      <div class="card-panel rounded-2xl p-5 border border-dark-700 shadow-xl space-y-4">
        
        <div class="border-b border-dark-800 pb-3 flex items-center justify-between">
          <h2 class="font-extrabold text-sm text-white flex items-center gap-2">
            <span class="w-6 h-6 rounded-full bg-brand-500/20 text-brand-400 border border-brand-500/40 flex items-center justify-center font-mono font-bold text-xs">1</span>
            <span>Sản Phẩm & Khóa Nhân Vật</span>
          </h2>
          <span class="text-[10px] text-sky-400 font-mono font-bold bg-sky-500/10 px-2 py-0.5 rounded border border-sky-500/30">Persona Sync 100%</span>
        </div>

        <!-- ⚡ 1-Click TikTok Shop Showcase Sync Bar -->
        <div class="p-3.5 rounded-xl bg-sky-950/40 border border-sky-500/40 space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-xs font-extrabold text-sky-300 flex items-center gap-1.5">
              <i class="fa-brands fa-tiktok text-sky-400"></i>
              <span>1-Click Đồng Bộ TikTok Showcase</span>
            </span>
            <span class="text-[10px] text-emerald-400 font-mono font-bold">Think-Zero Ready</span>
          </div>
          <div class="flex gap-2">
            <input type="text" id="tiktokShopTarget" value="@scmd_pro" placeholder="Nhập @username hoặc link Showcase..." class="flex-1 bg-dark-950 border border-dark-700 rounded-lg px-2.5 py-1.5 text-xs text-white outline-none font-semibold focus:border-brand-500">
            <button type="button" onclick="syncTikTokShowcase()" id="btnSyncShowcase" class="px-3 py-1.5 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-extrabold text-xs rounded-lg shadow transition-all flex items-center gap-1.5 whitespace-nowrap">
              <i class="fa-solid fa-cloud-arrow-down"></i>
              <span>Đồng Bộ</span>
            </button>
          </div>
          <!-- Synced Products Showcase List Pills -->
          <div id="showcaseProductPills" class="flex items-center gap-1.5 flex-wrap pt-1 hidden">
            <!-- Dynamic product buttons -->
          </div>
        </div>

        <!-- Brand & Slogan (Lớp 2: Thương Hiệu) -->
        <div class="grid grid-cols-2 gap-2 p-2.5 rounded-xl bg-dark-950 border border-dark-800">
          <div>
            <label class="block text-[11px] font-bold text-slate-300 mb-1 flex items-center gap-1">
              <i class="fa-solid fa-store text-sky-400"></i> Tên Shop Live:
            </label>
            <input type="text" id="aiShopName" value="SCMD FASHION STORE" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-900 border border-dark-700 rounded-lg px-2.5 py-1.5 text-xs text-sky-300 font-bold outline-none focus:border-brand-500">
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-300 mb-1 flex items-center gap-1">
              <i class="fa-solid fa-quote-left text-amber-400"></i> Slogan / Giới Thiệu:
            </label>
            <input type="text" id="aiShopSlogan" value="Chuyên Thời Trang Cao Cấp" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-900 border border-dark-700 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 outline-none focus:border-brand-500">
          </div>
        </div>

        <!-- Product Name -->
        <div>
          <label class="block text-xs font-bold text-slate-300 mb-1.5">🏷️ Tên Mặt Hàng Muốn Bán:</label>
          <input type="text" id="aiProdName" value="Áo Polo Thể Thao Nam Cao Cấp Co Giãn" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-950 border border-dark-700 rounded-xl px-3.5 py-2.5 text-xs text-white outline-none font-bold focus:border-brand-500">
        </div>

        <!-- Product Thumbnail & Full Gallery & Vault Location -->
        <div class="flex flex-col gap-2.5 p-2.5 rounded-xl bg-dark-950 border border-dark-800">
          <div class="flex items-center gap-3">
            <div class="relative group cursor-pointer" onclick="document.getElementById('productImageFileInput').click()" title="Bấm để tải ảnh chính">
              <img id="aiProdThumbnail" src="/assets/images/polo.jpg" alt="Thumbnail" class="w-14 h-14 rounded-lg object-cover border border-sky-500/40 shadow group-hover:opacity-75 transition-all">
              <div class="absolute inset-0 bg-black/60 rounded-lg flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                <i class="fa-solid fa-cloud-arrow-up text-sky-400 text-xs"></i>
              </div>
            </div>
            <input type="file" id="productImageFileInput" accept="image/*" class="hidden" onchange="handleProductImageUpload(event)">
            <input type="file" id="productMultiGalleryFileInput" accept="image/*" multiple class="hidden" onchange="handleMultiGalleryUpload(event)">
            
            <div class="flex-1 min-w-0">
              <div class="text-[10px] text-sky-400 font-bold uppercase tracking-wider flex items-center gap-1">
                <i class="fa-solid fa-camera"></i>
                <span id="aiProdCategoryBadge">Thời Trang Nam · Visual Anchor</span>
              </div>
              <div class="text-xs font-extrabold text-white truncate" id="aiProdVisualName">Áo Polo Thể Thao Nam</div>
              <div class="flex items-center gap-1.5 mt-1.5 flex-wrap">
                <button type="button" onclick="document.getElementById('productMultiGalleryFileInput').click()" class="text-[10px] px-2 py-0.5 bg-gradient-to-r from-sky-600 to-indigo-600 hover:from-sky-500 hover:to-indigo-500 text-white font-bold rounded shadow flex items-center gap-1">
                  <i class="fa-solid fa-images"></i> Tải Toàn Bộ Ảnh Thật (Multi)
                </button>
                <button type="button" onclick="document.getElementById('productImageFileInput').click()" class="text-[10px] px-2 py-0.5 bg-dark-800 hover:bg-dark-750 border border-slate-700 text-slate-300 font-bold rounded flex items-center gap-1">
                  <i class="fa-solid fa-upload"></i> Đổi Ảnh Bìa
                </button>
              </div>
            </div>
          </div>

          <!-- Multi-Angle Gallery Strip -->
          <div class="flex flex-col gap-1 pt-1.5 border-t border-dark-800/80">
            <div class="flex items-center justify-between text-[10px] font-bold text-slate-300">
              <span class="flex items-center gap-1 text-sky-400">
                <i class="fa-solid fa-photo-film"></i>
                <span>Bộ Ảnh Toàn Diện Trong Kho (Gallery):</span>
              </span>
              <span class="text-[9px] text-slate-400 font-mono" id="galleryCountBadge">2 ảnh</span>
            </div>
            <div id="productGalleryStrip" class="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-thin">
              <!-- Rendered dynamically -->
            </div>
          </div>

          <!-- 🎬 NEW v4.6.0: Product Vault Videos Section -->
          <div class="flex flex-col gap-1.5 pt-2 border-t border-dark-800/80">
            <div class="flex items-center justify-between text-[10px] font-bold text-slate-300">
              <span class="flex items-center gap-1 text-emerald-400">
                <i class="fa-solid fa-video"></i>
                <span>Kho Video Thật Sản Phẩm (Product Vault):</span>
              </span>
              <span class="text-[9px] text-slate-400 font-mono" id="vaultVideoCountBadge">0 video</span>
            </div>
            
            <input type="file" id="productVaultVideoInput" accept="video/mp4,video/webm,video/quicktime" multiple class="hidden" onchange="handleProductVaultVideoUpload(event)">
            
            <div class="flex items-center gap-1.5 flex-wrap">
              <button type="button" onclick="document.getElementById('productVaultVideoInput').click()" class="text-[10px] px-2.5 py-1 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold rounded-lg shadow flex items-center gap-1">
                <i class="fa-solid fa-cloud-arrow-up"></i> Nạp Video Vào Kho (Vault)
              </button>
              <button type="button" onclick="autoMapVaultVideosToSegments()" id="btnAutoMapVideos" class="text-[10px] px-2.5 py-1 bg-dark-800 hover:bg-dark-750 border border-emerald-500/40 text-emerald-300 font-bold rounded-lg flex items-center gap-1 shadow">
                <i class="fa-solid fa-wand-magic-sparkles"></i> 🧠 Tự Động Phân Bổ 4 Đoạn
              </button>
            </div>

            <div id="productVaultVideoStrip" class="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-thin min-h-[32px] pt-1">
              <!-- Rendered dynamically with video badges -->
              <span class="text-[10px] text-slate-500 italic">Chưa có video trong kho sản phẩm này. Bấm nút trên để tải lên.</span>
            </div>
          </div>

          <div class="pt-1.5 border-t border-dark-800 flex items-center justify-between text-[10px] font-mono text-slate-400">
            <span class="flex items-center gap-1 cursor-pointer hover:text-sky-300 transition-colors" onclick="copyVaultPath()" title="Bấm để sao chép đường dẫn thư mục">
              <i class="fa-solid fa-folder-open text-amber-400"></i>
              <span id="vaultLocationText">data/products_vault/SKU_POLO_01...</span>
              <i class="fa-regular fa-copy text-[9px] ml-1 text-slate-500"></i>
            </span>
            <span class="text-emerald-400 font-bold" id="vaultSyncStatusText">✓ Đã Lưu Cục Bộ</span>
          </div>
        </div>

        <!-- Tag & Stock Row -->
        <div class="grid grid-cols-3 gap-2">
          <div class="col-span-2">
            <label class="block text-[11px] font-bold text-slate-300 mb-1">🔥 Tag Ngành Hàng:</label>
            <select id="aiCategoryTag" onchange="updateWYSIWYGPreview()" class="w-full bg-dark-950 border border-dark-700 rounded-xl px-2 py-1.5 text-xs text-amber-300 font-bold outline-none focus:border-brand-500">
              <option value="🔥 TOP 1 XU HƯỚNG" selected>🔥 TOP 1 XU HƯỚNG</option>
              <option value="🔥 TOP 1 SẮC ĐẸP">🔥 TOP 1 SẮC ĐẸP</option>
              <option value="⚡ DEAL CHỚP NHOÁNG">⚡ DEAL CHỚP NHOÁNG</option>
              <option value="🏷️ HÀNG MỚI VỀ">🏷️ HÀNG MỚI VỀ</option>
              <option value="👑 HÀNG THIẾT KẾ">👑 HÀNG THIẾT KẾ</option>
              <option value="🎁 QUÀ TẶNG KHỦNG">🎁 QUÀ TẶNG KHỦNG</option>
            </select>
          </div>
          <div>
            <label class="block text-[11px] font-bold text-slate-300 mb-1">📦 Tồn Kho:</label>
            <input type="number" id="aiProdStock" value="50" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-950 border border-dark-700 rounded-xl px-2 py-1.5 text-xs text-amber-400 font-mono font-bold text-center outline-none focus:border-brand-500">
          </div>
        </div>

        <!-- Price & Discount -->
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-300 mb-1">💰 Giá Bán Gốc (VNĐ):</label>
            <input type="number" id="aiProdPrice" value="399000" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-950 border border-dark-700 rounded-xl px-3.5 py-2 text-xs text-emerald-400 font-mono font-bold outline-none focus:border-brand-500">
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-300 mb-1">🏷️ % Giảm Giá Live:</label>
            <input type="number" id="aiProdDiscount" value="35" oninput="updateWYSIWYGPreview()" class="w-full bg-dark-950 border border-dark-700 rounded-xl px-3.5 py-2 text-xs text-red-400 font-mono font-bold text-center outline-none focus:border-brand-500">
          </div>
        </div>

        <!-- Card Display Mode Selector (Lớp 2) -->
        <div class="p-2.5 rounded-xl bg-dark-950 border border-dark-800 space-y-1.5">
          <div class="flex items-center justify-between">
            <label class="text-[11px] font-bold text-sky-300 flex items-center gap-1">
              <i class="fa-solid fa-id-card text-sky-400"></i>
              <span>Chế Độ Thẻ Sản Phẩm Safe-Zone:</span>
            </label>
            <span class="text-[9px] text-emerald-400 font-mono font-bold" id="currentCardModeBadge">Mini Thu Gọn</span>
          </div>
          <div class="grid grid-cols-3 gap-1.5 text-xs font-bold">
            <button type="button" onclick="setCardDisplayMode('DORMANT')" id="btnCardModeDormant" class="py-1.5 px-2 rounded-xl border border-sky-500/60 bg-sky-950/60 text-sky-200 text-center transition-all text-[11px]">
              💊 Thu Gọn
            </button>
            <button type="button" onclick="setCardDisplayMode('HIGHLIGHT')" id="btnCardModeHighlight" class="py-1.5 px-2 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-center hover:border-slate-600 transition-all text-[11px]">
              🔥 Mở Rộng
            </button>
            <button type="button" onclick="setCardDisplayMode('URGENCY')" id="btnCardModeUrgency" class="py-1.5 px-2 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-center hover:border-slate-600 transition-all text-[11px]">
              ⚡ Flash Sale
            </button>
          </div>
        </div>

        <!-- Persona Lock Selector -->
        <div>
          <label class="block text-xs font-bold text-sky-300 mb-1.5 flex items-center gap-1.5">
            <i class="fa-solid fa-user-astronaut"></i>
            <span>🎭 Khóa Nhân Vật S-Live (Đồng Bộ 100% Kịch Bản & Prompt):</span>
          </label>
          <div class="grid grid-cols-2 gap-2 text-xs font-bold" id="personaSelectorGroup">
            <button type="button" onclick="selectPersona('MAI_LINH')" id="btnPersona-MAI_LINH" class="p-2.5 rounded-xl border border-sky-500/60 bg-sky-950/60 text-sky-200 text-left transition-all">
              👩 Mai Linh (S-Live Siêu Mẫu Thanh Lịch)
            </button>
            <button type="button" onclick="selectPersona('HA_MY')" id="btnPersona-HA_MY" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              👧 Hà My (S-Live GenZ Hot Trend)
            </button>
            <button type="button" onclick="selectPersona('MINH_QUAN')" id="btnPersona-MINH_QUAN" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              👨 Minh Quân (S-Live Nam Lịch Lãm)
            </button>
            <button type="button" onclick="selectPersona('DUC_ANH')" id="btnPersona-DUC_ANH" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              🧑 Đức Anh (S-Live Nam Thể Thao)
            </button>
          </div>
        </div>

        <!-- Tone Selector -->
        <div>
          <label class="block text-xs font-bold text-slate-300 mb-1.5">🎙️ Phong Cách Giọng Điệu Kịch Bản:</label>
          <div class="grid grid-cols-2 gap-2 text-xs font-bold" id="toneSelectorGroup">
            <button type="button" onclick="selectTone('VIRAL_GENZ')" id="btnTone-VIRAL_GENZ" class="p-2.5 rounded-xl border border-brand-500/50 bg-brand-500/20 text-brand-300 text-left transition-all">
              ⚡ GenZ Bắt Trend
            </button>
            <button type="button" onclick="selectTone('ELEGANT_LUXURY')" id="btnTone-ELEGANT_LUXURY" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              👑 Sang Trọng / Lịch Sự
            </button>
            <button type="button" onclick="selectTone('FAST_CLEARANCE')" id="btnTone-FAST_CLEARANCE" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              🔥 Xả Kho Gấp (FOMO)
            </button>
            <button type="button" onclick="selectTone('FRIENDLY_REVIEW')" id="btnTone-FRIENDLY_REVIEW" class="p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all">
              💬 Gần Gũi / Tâm Tình
            </button>
          </div>
        </div>

        <!-- Key Features -->
        <div>
          <label class="block text-xs font-bold text-slate-300 mb-1">✨ Điểm Nổi Bật Của Sản Phẩm:</label>
          <textarea id="aiProdFeatures" rows="2" class="w-full bg-dark-950 border border-dark-700 rounded-xl p-3 text-xs text-slate-200 outline-none resize-none focus:border-brand-500">Chống nước tuyệt đối hiệu ứng lá sen, lót lông cừu siêu ấm, khóa zip chống gỉ, đủ size từ 50-85kg</textarea>
        </div>

        <!-- 1-Click Generate Button -->
        <button type="button" onclick="generateThinkZeroCampaign()" id="btnGenerate" class="w-full py-3.5 bg-gradient-to-r from-sky-500 to-indigo-600 hover:from-sky-400 hover:to-indigo-500 text-white font-extrabold text-xs rounded-xl shadow-lg transition-all flex items-center justify-center gap-2">
          <i class="fa-solid fa-wand-magic-sparkles"></i>
          <span>1-CLICK TẠO KỊCH BẢN & PROMPT ĐỒNG BỘ</span>
        </button>

      </div>
    </section>

    <!-- CỘT 2 (5/12): BƯỚC 2 - KỊCH BẢN 4 PHÂN ĐOẠN & NẠP VIDEO TOÀN MÀN HÌNH -->
    <section class="lg:col-span-5 flex flex-col gap-4">
      <div class="card-panel rounded-2xl p-5 border border-dark-700 shadow-xl space-y-4">
        
        <div class="flex items-center justify-between border-b border-dark-800 pb-3">
          <div class="flex items-center gap-2">
            <span class="w-6 h-6 rounded-full bg-sky-500/20 text-sky-400 border border-sky-500/40 flex items-center justify-center font-mono font-bold text-xs">2</span>
            <div>
              <h2 class="font-extrabold text-sm text-white">Kịch Bản & Nạp Video 4 Phân Đoạn</h2>
              <p class="text-[11px] text-slate-400">Kéo thả video trực tiếp vào từng ô • Tự động phát toàn màn hình</p>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button onclick="loadSampleRealVideos()" class="px-3 py-1.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white text-xs font-bold flex items-center gap-1.5 transition-all shadow-md">
              <i class="fa-solid fa-clapperboard"></i>
              <span>Nạp 4 Video Có Sẵn</span>
            </button>
            <button onclick="copyAllPrompts()" class="px-3 py-1.5 rounded-xl bg-dark-800 hover:bg-dark-750 border border-dark-700 text-sky-300 text-xs font-bold flex items-center gap-1.5 transition-all shadow-md">
              <i class="fa-solid fa-copy text-sky-400"></i>
              <span>Copy 4 Prompt</span>
            </button>
          </div>
        </div>

        <!-- 🎬 LỚP 1: Chế Độ Phát Video B-Roll / Nền Toàn Cục -->
        <div class="p-3 rounded-xl bg-dark-950 border border-sky-500/40 flex items-center justify-between flex-wrap gap-2">
          <div class="flex items-center gap-2">
            <div class="w-7 h-7 rounded-lg bg-sky-500/20 text-sky-400 flex items-center justify-center text-xs font-bold">
              <i class="fa-solid fa-layer-group"></i>
            </div>
            <div>
              <div class="text-xs font-extrabold text-white flex items-center gap-1.5">
                <span>🎬 LỚP 1: Chế Độ Phát Video B-Roll / Nền</span>
                <span class="text-[9px] text-emerald-400 font-mono font-bold" id="videoLayoutBadge">Toàn Màn Hình</span>
              </div>
              <div class="text-[10px] text-slate-400">Chọn cơ chế hiển thị video nguồn phát lên phòng Live</div>
            </div>
          </div>
          <div class="flex items-center gap-1.5">
            <button type="button" onclick="setGlobalVideoLayout('FULL_SCREEN')" id="btnVideoLayoutFull" class="px-2.5 py-1 rounded-lg bg-sky-500/20 border border-sky-500/50 text-sky-300 text-[11px] font-bold transition">
              📺 Toàn Màn Hình
            </button>
            <button type="button" onclick="setGlobalVideoLayout('PIP_CORNER')" id="btnVideoLayoutPip" class="px-2.5 py-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 text-[11px] font-bold transition">
              🖼️ PIP Góc Phải
            </button>
            <button type="button" onclick="setGlobalVideoLayout('AUTO_LOOP')" id="btnVideoLayoutAuto" class="px-2.5 py-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 text-[11px] font-bold transition">
              🔄 Tự Xoay Vòng
            </button>
          </div>
        </div>

        <!-- 4 Segments List -->
        <div class="space-y-3.5" id="studio-segments-container">
          
          <!-- SEGMENT 1 (HOOK) -->
          <div class="p-3.5 rounded-xl bg-dark-950 border border-sky-500/40 space-y-2.5 transition-all shadow-md" id="seg-card-1" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event, 1)" ondrop="handleDropVideo(event, 1)">
            <div class="flex items-center justify-between">
              <span class="text-xs font-extrabold text-sky-400 flex items-center gap-1.5">
                <i class="fa-solid fa-play"></i>
                <span id="title-1">1. Lời Chào & Mở Đầu (Hook)</span>
              </span>
              <div class="flex items-center gap-1">
                <select id="layout-select-1" onchange="changeSegmentLayout(1)" class="bg-dark-900 border border-dark-700 text-slate-200 text-[10px] font-bold rounded-lg px-2 py-1 outline-none">
                  <option value="FULL_SCREEN" selected>📺 Toàn Màn Hình</option>
                  <option value="PIP_CORNER">🖼️ Góc Phải PIP</option>
                  <option value="NONE">🤖 Chỉ MC Ảo</option>
                </select>
                <button type="button" onclick="previewSegment(1)" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-700 border border-dark-700 text-slate-300 rounded-lg text-[10px] font-bold">
                  👁️ Xem Thử
                </button>
              </div>
            </div>
            <textarea id="script-1" rows="2" class="w-full bg-dark-900 border border-dark-800 rounded-lg p-2 text-xs text-slate-100 outline-none font-medium resize-none">Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop em nha! Hôm nay shop em lên deal cực kỳ sốc!</textarea>
            
            <div class="p-2.5 rounded-lg bg-dark-900/80 border border-dark-800 space-y-2">
              <div class="flex items-center justify-between text-[11px]">
                <span class="text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-camera-movie"></i>
                  <span>Prompt Veo 3:</span>
                </span>
                <button type="button" onclick="copyPromptText(1)" class="text-sky-400 hover:text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-copy"></i>
                  <span>Copy</span>
                </button>
              </div>
              <p id="prompt-1" class="text-[10px] font-mono text-slate-300 bg-dark-950 p-2 rounded border border-dark-800 break-words leading-relaxed max-h-16 overflow-y-auto">
                Cinematic vertical video (9:16), shot on location in S-Live official studio, professional commercial videography, S-Live creator breathtakingly stunning 24-year-old Vietnamese female supermodel host, drop-dead gorgeous facial beauty, flawless radiant porcelain glass-skin complexion, magnetic expressive eyes with glamorous soft smoky makeup, glossy alluring lips, chic voluminous modern layered wavy hair, alluring hourglass model figure with slender toned waist and graceful long neckline, dressed in glamorous high-fashion luxury styling wearing a form-fitting designer emerald-green blazer over an exquisite fine white silk camisole top, minimalist gold chain necklace, in S-Live official live commerce studio, looking directly into camera with charming eye contact, speaking natural fluent Vietnamese with a soft, gentle, sweet and melodious voice, holding and presenting Áo Polo Thể Thao Nam proudly with natural fluid hand movements, lively conversational expressions welcoming audience to S-Live --ar 9:16 --duration 4s --visual_anchor 'Áo Polo Thể Thao Nam' --slive_sync --no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics
              </p>
              <div class="flex items-center justify-between pt-1">
                <input type="file" id="file-video-1" accept="video/mp4,video/webm" class="hidden" onchange="handleManualVideoUpload(1, event)">
                <button type="button" onclick="document.getElementById('file-video-1').click()" class="px-3 py-1.5 bg-dark-800 hover:bg-dark-750 border border-sky-500/40 text-sky-200 rounded-lg text-xs font-bold flex items-center gap-1.5 shadow">
                  <i class="fa-solid fa-folder-open"></i>
                  <span>📁 Kéo Thả / Chọn Video</span>
                </button>
                <span id="video-status-1" class="text-[11px] text-slate-400 font-mono">Chưa nạp video</span>
              </div>
            </div>
          </div>

          <!-- SEGMENT 2 (BODY B-ROLL) -->
          <div class="p-3.5 rounded-xl bg-dark-950 border border-dark-800 space-y-2.5 transition-all shadow-md" id="seg-card-2" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event, 2)" ondrop="handleDropVideo(event, 2)">
            <div class="flex items-center justify-between">
              <span class="text-xs font-extrabold text-emerald-400 flex items-center gap-1.5">
                <i class="fa-solid fa-magnifying-glass-plus"></i>
                <span id="title-2">2. Cận Cảnh Chi Tiết Sản Phẩm (B-Roll)</span>
              </span>
              <div class="flex items-center gap-1">
                <select id="layout-select-2" onchange="changeSegmentLayout(2)" class="bg-dark-900 border border-dark-700 text-slate-200 text-[10px] font-bold rounded-lg px-2 py-1 outline-none">
                  <option value="FULL_SCREEN" selected>📺 Toàn Màn Hình</option>
                  <option value="PIP_CORNER">🖼️ Góc Phải PIP</option>
                  <option value="NONE">🤖 Chỉ MC Ảo</option>
                </select>
                <button type="button" onclick="previewSegment(2)" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-700 border border-dark-700 text-slate-300 rounded-lg text-[10px] font-bold">
                  👁️ Xem Thử
                </button>
              </div>
            </div>
            <textarea id="script-2" rows="2" class="w-full bg-dark-900 border border-dark-800 rounded-lg p-2 text-xs text-slate-100 outline-none font-medium resize-none">Mời các bác cùng xem cận cảnh chất liệu cao cấp chống nước hiệu ứng lá sen và đường may cực kỳ sắc sảo này nha!</textarea>
            
            <div class="p-2.5 rounded-lg bg-dark-900/80 border border-dark-800 space-y-2">
              <div class="flex items-center justify-between text-[11px]">
                <span class="text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-camera-movie"></i>
                  <span>Prompt Veo 3:</span>
                </span>
                <button type="button" onclick="copyPromptText(2)" class="text-sky-400 hover:text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-copy"></i>
                  <span>Copy</span>
                </button>
              </div>
              <p id="prompt-2" class="text-[10px] font-mono text-slate-300 bg-dark-950 p-2 rounded border border-dark-800 break-words leading-relaxed max-h-16 overflow-y-auto">
                Cinematic vertical video (9:16), shot on location in S-Live official studio, extreme macro 8k close-up commercial B-roll of Áo Polo Thể Thao Nam, capturing authentic material textures, colors and fine craftsmanship in S-Live official live commerce studio --ar 9:16 --duration 6s --product_focus 'Áo Polo Thể Thao Nam' --no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics
              </p>
              <div class="flex items-center justify-between pt-1">
                <input type="file" id="file-video-2" accept="video/mp4,video/webm" class="hidden" onchange="handleManualVideoUpload(2, event)">
                <button type="button" onclick="document.getElementById('file-video-2').click()" class="px-3 py-1.5 bg-dark-800 hover:bg-dark-750 border border-sky-500/40 text-sky-200 rounded-lg text-xs font-bold flex items-center gap-1.5 shadow">
                  <i class="fa-solid fa-folder-open"></i>
                  <span>📁 Kéo Thả / Chọn Video</span>
                </button>
                <span id="video-status-2" class="text-[11px] text-slate-400 font-mono">Chưa nạp video</span>
              </div>
            </div>
          </div>

          <!-- SEGMENT 3 (TRY-ON) -->
          <div class="p-3.5 rounded-xl bg-dark-950 border border-dark-800 space-y-2.5 transition-all shadow-md" id="seg-card-3" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event, 3)" ondrop="handleDropVideo(event, 3)">
            <div class="flex items-center justify-between">
              <span class="text-xs font-extrabold text-amber-400 flex items-center gap-1.5">
                <i class="fa-solid fa-person-rays"></i>
                <span id="title-3">3. Người Mẫu Mặc Thử Lên Form</span>
              </span>
              <div class="flex items-center gap-1">
                <select id="layout-select-3" onchange="changeSegmentLayout(3)" class="bg-dark-900 border border-dark-700 text-slate-200 text-[10px] font-bold rounded-lg px-2 py-1 outline-none">
                  <option value="FULL_SCREEN" selected>📺 Toàn Màn Hình</option>
                  <option value="PIP_CORNER">🖼️ Góc Phải PIP</option>
                  <option value="NONE">🤖 Chỉ MC Ảo</option>
                </select>
                <button type="button" onclick="previewSegment(3)" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-700 border border-dark-700 text-slate-300 rounded-lg text-[10px] font-bold">
                  👁️ Xem Thử
                </button>
              </div>
            </div>
            <textarea id="script-3" rows="2" class="w-full bg-dark-900 border border-dark-800 rounded-lg p-2 text-xs text-slate-100 outline-none font-medium resize-none">Khi mặc lên người thì form cực kỳ tôn dáng và sang trọng, phối đồ đi làm hay đi chơi đều rất đẹp ạ!</textarea>
            
            <div class="p-2.5 rounded-lg bg-dark-900/80 border border-dark-800 space-y-2">
              <div class="flex items-center justify-between text-[11px]">
                <span class="text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-camera-movie"></i>
                  <span>Prompt Veo 3:</span>
                </span>
                <button type="button" onclick="copyPromptText(3)" class="text-sky-400 hover:text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-copy"></i>
                  <span>Copy</span>
                </button>
              </div>
              <p id="prompt-3" class="text-[10px] font-mono text-slate-300 bg-dark-950 p-2 rounded border border-dark-800 break-words leading-relaxed max-h-16 overflow-y-auto">
                Cinematic vertical video (9:16), shot on location in S-Live official studio, cinematic lifestyle try-on commercial, S-Live creator breathtakingly stunning 24-year-old Vietnamese female supermodel host, drop-dead gorgeous facial beauty, flawless radiant porcelain glass-skin complexion, in S-Live official live commerce studio, elegantly wearing and demonstrating Áo Polo Thể Thao Nam, speaking natural fluent Vietnamese with a soft, gentle and charming tone, turning smoothly 45 degrees showcasing stunning body silhouette and flawless styling --ar 9:16 --duration 6s --persona_locked 'S-Live Host' --no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics
              </p>
              <div class="flex items-center justify-between pt-1">
                <input type="file" id="file-video-3" accept="video/mp4,video/webm" class="hidden" onchange="handleManualVideoUpload(3, event)">
                <button type="button" onclick="document.getElementById('file-video-3').click()" class="px-3 py-1.5 bg-dark-800 hover:bg-dark-750 border border-sky-500/40 text-sky-200 rounded-lg text-xs font-bold flex items-center gap-1.5 shadow">
                  <i class="fa-solid fa-folder-open"></i>
                  <span>📁 Kéo Thả / Chọn Video</span>
                </button>
                <span id="video-status-3" class="text-[11px] text-slate-400 font-mono">Chưa nạp video</span>
              </div>
            </div>
          </div>

          <!-- SEGMENT 4 (CTA) -->
          <div class="p-3.5 rounded-xl bg-dark-950 border border-dark-800 space-y-2.5 transition-all shadow-md" id="seg-card-4" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event, 4)" ondrop="handleDropVideo(event, 4)">
            <div class="flex items-center justify-between">
              <span class="text-xs font-extrabold text-red-400 flex items-center gap-1.5">
                <i class="fa-solid fa-fire"></i>
                <span id="title-4">4. Kêu Gọi Hành Động Chốt Đơn (CTA)</span>
              </span>
              <div class="flex items-center gap-1">
                <select id="layout-select-4" onchange="changeSegmentLayout(4)" class="bg-dark-900 border border-dark-700 text-slate-200 text-[10px] font-bold rounded-lg px-2 py-1 outline-none">
                  <option value="FULL_SCREEN" selected>📺 Toàn Màn Hình</option>
                  <option value="PIP_CORNER">🖼️ Góc Phải PIP</option>
                  <option value="NONE">🤖 Chỉ MC Ảo</option>
                </select>
                <button type="button" onclick="previewSegment(4)" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-700 border border-dark-700 text-slate-300 rounded-lg text-[10px] font-bold">
                  👁️ Xem Thử
                </button>
              </div>
            </div>
            <textarea id="script-4" rows="2" class="w-full bg-dark-900 border border-dark-800 rounded-lg p-2 text-xs text-slate-100 outline-none font-medium resize-none">Số lượng mã giảm giá chỉ còn rất ít thôi cả nhà ơi! Các bác nhanh tay bấm ngay vào giỏ hàng góc trái màn hình để nhận ưu đãi nha!</textarea>
            
            <div class="p-2.5 rounded-lg bg-dark-900/80 border border-dark-800 space-y-2">
              <div class="flex items-center justify-between text-[11px]">
                <span class="text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-camera-movie"></i>
                  <span>Prompt Veo 3:</span>
                </span>
                <button type="button" onclick="copyPromptText(4)" class="text-sky-400 hover:text-sky-300 font-bold flex items-center gap-1">
                  <i class="fa-solid fa-copy"></i>
                  <span>Copy</span>
                </button>
              </div>
              <p id="prompt-4" class="text-[10px] font-mono text-slate-300 bg-dark-950 p-2 rounded border border-dark-800 break-words leading-relaxed max-h-16 overflow-y-auto">
                Cinematic 9:16 vertical commercial, Vietnamese professional female host Mai Linh pointing enthusiastically towards bottom corner call-to-action, high energy live stream atmosphere.
              </p>
              <div class="flex items-center justify-between pt-1">
                <input type="file" id="file-video-4" accept="video/mp4,video/webm" class="hidden" onchange="handleManualVideoUpload(4, event)">
                <button type="button" onclick="document.getElementById('file-video-4').click()" class="px-3 py-1.5 bg-dark-800 hover:bg-dark-750 border border-sky-500/40 text-sky-200 rounded-lg text-xs font-bold flex items-center gap-1.5 shadow">
                  <i class="fa-solid fa-folder-open"></i>
                  <span>📁 Kéo Thả / Chọn Video</span>
                </button>
                <span id="video-status-4" class="text-[11px] text-slate-400 font-mono">Chưa nạp video</span>
              </div>
            </div>
          </div>

        </div>

      </div>
    </section>

    <!-- CỘT 3 (3.5/12): BƯỚC 3 - MÀN HÌNH XEM TRƯỚC 9:16 (5-LAYER COMPOSITOR PREVIEW) -->
    <section class="lg:col-span-3 flex flex-col gap-4">
      <div class="card-panel rounded-2xl p-5 border border-dark-700 shadow-xl flex flex-col items-center">
        
        <div class="w-full flex items-center justify-between border-b border-dark-800 pb-3 mb-4">
          <div class="flex items-center gap-2">
            <span class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 flex items-center justify-center font-mono font-bold text-xs">3</span>
            <h2 class="font-extrabold text-sm text-white">Xem Trước Monitor 9:16</h2>
          </div>
          <span id="previewSegBadge" class="text-[10px] font-bold bg-sky-500/20 text-sky-300 border border-sky-500/40 px-2 py-0.5 rounded font-mono">Phân Đoạn 1</span>
        </div>

        <!-- 9:16 Studio Stage Canvas & 5-Layer Compositor Monitor -->
        <div class="relative w-full max-w-[280px] aspect-[9/16] bg-black rounded-2xl overflow-hidden shadow-2xl border-2 border-sky-500/40 flex items-center justify-center">
          
          <!-- Layer 1: Full Screen Video Player -->
          <video id="studio-live-video" loop playsinline autoplay class="hidden w-full h-full object-cover absolute inset-0 z-10 bg-black"></video>

          <!-- Layer 2: Brand & Live Bar (WYSIWYG Synchronized) -->
          <div id="previewBrandBar" class="absolute top-2.5 left-2.5 right-2.5 z-30 flex items-center justify-between pointer-events-none">
            <div class="bg-dark-950/85 border border-sky-500/30 px-2 py-0.5 rounded-full text-[9px] font-extrabold flex items-center gap-1.5 backdrop-blur-md">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span>
              <span id="previewShopBadge" class="text-sky-300 truncate max-w-[95px]">SCMD STORE</span>
            </div>
            <span id="previewCategoryBadge" class="bg-dark-950/80 border border-white/10 px-2 py-0.5 rounded-full text-[8px] font-bold text-amber-300 truncate max-w-[80px]">🔥 TOP 1 XU HƯỚNG</span>
          </div>

          <!-- Layer 3: 3D Co-Host Mascot Canvas (WYSIWYG Synchronized with OBS Overlay) -->
          <div id="studio-mc-wrapper" class="layer-mascot pos-bottom-right absolute z-25 pointer-events-none flex items-center justify-center transition-all duration-300" style="width: 28%; aspect-ratio: 7/10; top: 40%; right: 4%;">
            <canvas id="studio-mc-canvas" width="600" height="900" class="w-full h-full object-contain"></canvas>
          </div>

          <!-- PIP Corner Video (When enabled) -->
          <div id="studio-pip-container" class="hidden absolute top-24 left-2.5 w-18 aspect-[9/16] rounded-lg overflow-hidden border-2 border-brand-400 shadow-2xl z-35 bg-black">
            <video id="studio-pip-video" loop playsinline autoplay class="w-full h-full object-cover"></video>
          </div>

          <!-- Layer 2 / 4: TikTok Safe-Zone Top-Right Product Card (WYSIWYG 3-State Compliant) -->
          <div id="previewProdCardContainer" class="absolute top-9 right-2.5 z-40 bg-dark-950/95 border border-sky-500/50 rounded-xl p-1.5 flex items-center gap-2 shadow-xl backdrop-blur-md max-w-[170px] transition-all">
            <img id="previewProdMiniImg" src="/assets/images/polo.jpg" alt="Mini" class="w-8 h-8 rounded-lg object-cover border border-dark-700 shadow-sm shrink-0">
            <div class="flex flex-col min-w-0">
              <span class="text-[9px] font-extrabold text-white truncate" id="previewProdMiniTitle">Áo Polo Thể Thao</span>
              <div class="flex items-center gap-1">
                <span class="text-[10px] font-black text-emerald-400 font-mono" id="previewProdMiniPrice">139.998đ</span>
                <span class="text-[8px] text-slate-400 font-mono line-through" id="previewProdMiniBasePrice">399.000đ</span>
              </div>
              <span class="text-[7px] text-amber-400 font-extrabold uppercase tracking-widest truncate" id="previewProdStockBadge">⚡ CÒN 50 CHIẾC</span>
            </div>
          </div>

          <!-- Layer 4: Bottom Preview Subtitle -->
          <div class="absolute bottom-2.5 left-2.5 right-2.5 z-40 bg-dark-950/90 backdrop-blur-md rounded-xl p-2 border border-slate-700/60 shadow-lg pointer-events-none">
            <p id="previewSubtitleText" class="text-slate-100 font-bold text-[10px] leading-tight line-clamp-2">
              "Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop em nha!"
            </p>
          </div>
        </div>

        <!-- 🤖 LỚP 3: CẤU HÌNH MC ẢO CHATBOT A-HOST -->
        <div class="w-full mt-3 p-3 rounded-xl bg-dark-950 border border-dark-800 space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-purple-400 flex items-center gap-1">
              <i class="fa-solid fa-robot"></i> 🤖 LỚP 3: MC Ảo Chatbot A-HOST
            </span>
            <button type="button" onclick="toggleMCOnOff()" id="btnToggleMCOnOff" class="px-2 py-0.5 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 text-[10px] font-bold transition">
              ✓ Đang Bật MC
            </button>
          </div>
          
          <!-- Vị trí & Chế Độ Bay Lượn Của Mascot -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-[10px] font-bold text-slate-300">📍 Chế Độ Bay & Vị Trí Mascot:</label>
              <div class="flex items-center gap-2">
                <button type="button" onclick="triggerStudioMCSpin()" class="text-[10px] font-bold text-pink-400 hover:text-pink-300 flex items-center gap-1" title="Biểu diễn nhào lộn 360 độ">
                  <i class="fa-solid fa-rotate"></i> <span>Xoay 360°</span>
                </button>
                <button type="button" onclick="triggerStudioVictoryCelebration()" class="text-[10px] font-bold text-amber-400 hover:text-amber-300 flex items-center gap-1" title="Vinh danh người mua và bay xoáy ốc">
                  <i class="fa-solid fa-crown"></i> <span>Vinh Danh 🏆</span>
                </button>
              </div>
            </div>
            <div class="grid grid-cols-4 gap-1 text-[9px] font-bold">
              <button type="button" onclick="setMCPositionMode('AUTO_ROAM')" id="btnMCPosRoam" class="py-1 px-1 rounded-lg bg-emerald-600/30 border border-emerald-500/50 text-emerald-200 transition text-center truncate">
                ✨ Bay Tự Do
              </button>
              <button type="button" onclick="setMCPositionMode('MID_RIGHT')" id="btnMCPosRight" class="py-1 px-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 transition text-center truncate">
                👉 Góc Phải
              </button>
              <button type="button" onclick="setMCPositionMode('MID_LEFT')" id="btnMCPosLeft" class="py-1 px-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 transition text-center truncate">
                👈 Góc Trái
              </button>
              <button type="button" onclick="setMCPositionMode('MID_CENTER')" id="btnMCPosCenter" class="py-1 px-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 transition text-center truncate">
                🎯 Trung Tâm
              </button>
            </div>
          </div>

          <!-- Giọng đọc AI đọc bình luận -->
          <div>
            <div class="flex items-center justify-between mb-1">
              <label class="text-[10px] font-bold text-slate-300">🎙️ Giọng Đọc AI Trả Lời Bình Luận:</label>
              <button type="button" onclick="testPlayAiVoice()" class="text-[10px] font-bold text-sky-400 hover:text-sky-300 flex items-center gap-1">
                <i class="fa-solid fa-volume-high"></i> <span>Nghe Thử</span>
              </button>
            </div>
            <select id="aiVoiceSelect" onchange="changeAiVoice(this.value)" class="w-full bg-dark-900 border border-dark-700 text-slate-200 text-[11px] font-bold rounded-lg px-2.5 py-1.5 outline-none focus:border-brand-500">
              <option value="vi-VN-HoaiMyNeural" selected>Hoài My — Nữ Miền Bắc (Truyền Cảm, Ngọt Ngào)</option>
              <option value="female_southern_warm">Mai Phương — Nữ Miền Nam (Ấm Áp, Thân Thiện)</option>
              <option value="vi-VN-NamMinhNeural">Nam Minh — Nam Trẻ (Trầm Ấm, Uy Lực)</option>
              <option value="female_northern_clear">Thanh Mai — Nữ Miền Bắc (Trong Trẻo, Nhanh Nhẹn)</option>
            </select>
          </div>
        </div>

        <!-- 🎵 LỚP ÂM THANH NỀN (BGM & SOUND ATMOSPHERE) -->
        <div class="w-full mt-2.5 p-3 rounded-xl bg-dark-950 border border-dark-800 space-y-2">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-pink-400 flex items-center gap-1">
              <i class="fa-solid fa-music"></i> 🎵 LỚP ÂM THANH NỀN (BGM)
            </span>
            <span id="bgmStatusText" class="text-[10px] font-bold text-emerald-400">BGM Đang Sẵn Sàng</span>
          </div>

          <!-- Chọn bài nhạc nền -->
          <div>
            <label class="block text-[10px] font-bold text-slate-300 mb-1">🎶 Chọn Bài Nhạc Nền Livestream:</label>
            <select id="bgmTrackSelect" onchange="changeBgmTrack(this.value)" class="w-full bg-dark-900 border border-dark-700 text-pink-300 text-[11px] font-bold rounded-lg px-2.5 py-1.5 outline-none focus:border-brand-500">
              <option value="trendy_vibrant" selected>⚡ Nhịp điệu Livestream Trendy (Vibrant Upbeat)</option>
              <option value="acoustic_relax">🌿 Nhẹ nhàng Acoustic (Relaxed & Cozy)</option>
              <option value="edm_sale">🔥 Sôi động EDM Sale FOMO (Cao trào Chốt đơn)</option>
              <option value="lofi_chill">☕ Lofi Chillout Ban Đêm (Thư giãn)</option>
              <option value="none">🔇 Tắt Nhạc Nền (Chỉ Giọng Đọc & Video)</option>
            </select>
          </div>

          <!-- Volume slider + Nghe thử -->
          <div class="flex items-center gap-2 pt-0.5">
            <span class="text-[10px] text-slate-400 font-semibold shrink-0">Âm Lượng BGM:</span>
            <input type="range" id="bgmVolumeSlider" min="0" max="100" value="30" oninput="setBgmVolume(this.value)" class="w-full h-1.5 bg-dark-800 rounded-lg appearance-none cursor-pointer accent-pink-500">
            <span id="bgmVolText" class="text-[10px] font-mono font-bold text-pink-400 shrink-0">30%</span>
          </div>

          <div class="grid grid-cols-2 gap-1.5 pt-0.5">
            <button type="button" onclick="toggleBgmTest()" id="btnBgmTest" class="py-1.5 px-2 bg-pink-950/60 hover:bg-pink-900/80 border border-pink-800/40 text-pink-300 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition">
              <i class="fa-solid fa-play" id="iconBgmTest"></i>
              <span id="labelBgmTest">Nghe Thử BGM</span>
            </button>
            <button type="button" onclick="speakCurrentSegment()" id="btnStudioSpeakSeg" class="py-1.5 px-2 bg-purple-950/60 hover:bg-purple-900/80 border border-purple-800/40 text-purple-300 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition">
              <i class="fa-solid fa-microphone-lines text-purple-400"></i>
              <span>Nghe Thử Giọng MC</span>
            </button>
          </div>
        </div>

        <!-- Video Sound Control Bar -->
        <div class="w-full mt-2.5 p-3 rounded-xl bg-dark-950 border border-dark-800 flex flex-col gap-2">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">🔊 Âm Thanh Video Stream</span>
            <span id="studioAudioStatus" class="text-[10px] font-bold text-emerald-400">100%</span>
          </div>
          <div class="flex items-center gap-2">
            <button onclick="toggleStudioVideoAudio()" id="btnStudioVideoAudio" class="py-1.5 px-2.5 bg-dark-800 hover:bg-dark-750 border border-dark-700 text-slate-200 rounded-xl text-[10px] font-bold flex items-center justify-center gap-1.5 transition shrink-0">
              <i class="fa-solid fa-volume-high text-emerald-400" id="iconStudioVideoAudio"></i>
              <span id="labelStudioVideoAudio">Tắt Tiếng</span>
            </button>
            <input type="range" id="studioVideoVolume" min="0" max="100" value="100" oninput="setStudioVideoVolume(this.value)" class="w-full h-1.5 bg-dark-800 rounded-lg appearance-none cursor-pointer accent-brand-500">
            <span id="studioVideoVolText" class="text-[10px] font-mono font-bold text-slate-300 shrink-0">100%</span>
          </div>
        </div>

        <!-- Live Readiness Checklist -->
        <div class="w-full mt-2.5 p-3 rounded-xl bg-dark-950 border border-dark-800 space-y-1.5 text-[11px] font-semibold">
          <div class="text-xs font-bold text-slate-300 flex items-center justify-between border-b border-dark-800 pb-1">
            <span>🛡️ Độ Sẵn Sàng 3 Lớp & Live:</span>
            <span id="readinessScore" class="text-emerald-400 font-mono font-extrabold">Đang Kiểm Tra...</span>
          </div>
          <div id="readinessChecklistItems" class="space-y-1 pt-0.5">
            <div class="flex items-center gap-1.5 text-emerald-400">
              <i class="fa-solid fa-check"></i> <span>Lớp 1: Video B-Roll toàn màn hình</span>
            </div>
            <div class="flex items-center gap-1.5 text-emerald-400">
              <i class="fa-solid fa-check"></i> <span>Lớp 2: Thẻ sản phẩm & Slogan thương hiệu</span>
            </div>
            <div class="flex items-center gap-1.5 text-emerald-400">
              <i class="fa-solid fa-check"></i> <span>Lớp 3: MC Ảo A-HOST Safe-Zone đã khóa</span>
            </div>
            <div class="flex items-center gap-1.5 text-emerald-400">
              <i class="fa-solid fa-check"></i> <span>Lớp Âm thanh: BGM & Ducking 15% kích hoạt</span>
            </div>
          </div>
        </div>

        <!-- Apply Button -->
        <button onclick="applyAllToLive()" class="w-full mt-3 py-3.5 bg-gradient-to-r from-brand-500 to-sky-400 hover:from-brand-400 hover:to-sky-300 text-dark-950 font-black text-xs rounded-xl shadow-xl transition-all flex items-center justify-center gap-2">
          <i class="fa-solid fa-bolt"></i>
          <span>ÁP DỤNG & ĐỒNG BỘ TOÀN BỘ VÀO PHÒNG LIVE</span>
        </button>

      </div>
    </section>

  </main>

  <!-- Notification Toast -->
  <div id="studioToast" class="fixed bottom-6 right-6 px-4 py-3 rounded-xl bg-dark-900 border border-sky-500/50 text-white font-bold text-xs shadow-2xl transition-all duration-300 opacity-0 pointer-events-none z-50 flex items-center gap-2">
    <i class="fa-solid fa-circle-check text-emerald-400 text-sm"></i>
    <span id="toastMsg">Thông báo</span>
  </div>

  <script src="mc_renderer.js?v=11.0"></script>
  <script src="video_store.js?v=11.0"></script>
  <script src="layout_resolver.js?v=11.0"></script>
  <script src="mc_speech.js?v=11.0"></script>
  <script src="studio.js?v=11.0"></script>
</body>
</html>

```


======================================================================
### FILE: `ui/studio.js` (1913 lines)
======================================================================

```javascript
/**
 * SCMD AI Live Studio - Client Engine (v3.0 Multi-Product Edition)
 * 1-Click Multi-Product Showcase Sync, Independent 4-Phase Scripts & 4-Video Package Repository.
 */

function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// [BẢO MẬT] URL Token Sanitizer & Runtime Authentication Preservation
function initAuthSecurity() {
    try {
        const urlParams = new URLSearchParams(window.location.search);
        const token = urlParams.get('token');
        if (token) {
            window.__SCMD_AUTH_TOKEN__ = token;
            try { sessionStorage.setItem('__SCMD_AUTH_TOKEN__', token); } catch(e) {}
            urlParams.delete('token');
            const cleanQuery = urlParams.toString() ? '?' + urlParams.toString() : '';
            const cleanUrl = window.location.pathname + cleanQuery + window.location.hash;
            window.history.replaceState(null, '', cleanUrl);
        } else {
            try {
                const saved = sessionStorage.getItem('__SCMD_AUTH_TOKEN__');
                if (saved) window.__SCMD_AUTH_TOKEN__ = saved;
            } catch(e) {}
        }
    } catch(e) {}
}
initAuthSecurity();

function renderShowcasePills(products = []) {
    const container = document.getElementById('showcasePillsContainer');
    if (!container) return;
    container.innerHTML = products.map(p => `
        <div class="showcase-pill" data-id="${escapeHtml(p.product_id)}">
            <span>${escapeHtml((p.name || 'Sản phẩm'))}</span>
        </div>
    `).join('');
}

function renderVideoVault(files = []) {
    const container = document.getElementById('videoVaultContainer');
    if (!container) return;
    container.innerHTML = files.map(fname => `
        <div class="vault-item">
            <span>${escapeHtml(fname)}</span>
        </div>
    `).join('');
}

// [BẢO MẬT] Tự động đính kèm X-SCMD-Token vào mọi request nếu có
const _originalFetch = window.fetch;
window.fetch = function (url, options = {}) {
    options = options || {};
    const token = window.__SCMD_AUTH_TOKEN__ || (new URLSearchParams(window.location.search)).get('token');
    if (token) {
        if (options.headers instanceof Headers) {
            if (!options.headers.has('X-SCMD-Token')) {
                options.headers.set('X-SCMD-Token', token);
            }
        } else {
            options.headers = Object.assign({}, options.headers, { 'X-SCMD-Token': token });
        }
    }
    return _originalFetch(url, options);
};

let selectedTone = 'VIRAL_GENZ';
let selectedPersona = 'MAI_LINH';
let studioMC = null;
let currentCampaignPlan = null;
let activeProductId = 'SKU_POLO_01';

// In-Memory Multi-Product Store: { [productId]: { info, plan, videos: {1:..., 2:..., 3:..., 4:...} } }
let multiProductStore = {};
let syncedShowcaseProducts = [];

// Pointer for current product's active videos
let uploadedVideos = {
    1: null,
    2: null,
    3: null,
    4: null
};

window.addEventListener('DOMContentLoaded', async () => {
    const canvas = document.getElementById('studio-mc-canvas');
    if (canvas && typeof VirtualMCRenderer !== 'undefined') {
        studioMC = new VirtualMCRenderer(canvas);
        studioMC.start();
    }
    
    // Auto-sync default @scmd_pro showcase on load & check readiness
    await syncTikTokShowcase();
    await updateStudioReadinessChecklist();
});

// ⚡ 1-Click Sample Presets for End-User
async function loadSamplePreset(presetType) {
    const presets = {
        polo: {
            id: "SKU_POLO_01",
            name: "Áo Polo Thể Thao Nam Cao Cấp Co Giãn 4 Chiều",
            price: 299999,
            discount: 53,
            persona: "MAI_LINH",
            tone: "VIRAL_GENZ",
            category: "Thời Trang Nam",
            features: "Vải cá sấu poly-cotton co giãn 4 chiều, chống nhăn, thấm hút mồ hôi, form ôm tôn dáng"
        },
        jacket: {
            id: "SKU_JACKET_02",
            name: "Áo Khoác Gió Nam Chống Nước Lá Sen 2 Lớp",
            price: 450000,
            discount: 40,
            persona: "MINH_QUAN",
            tone: "FAST_CLEARANCE",
            category: "Thời Trang Nam",
            features: "Chống nước tuyệt đối hiệu ứng lá sen, lót lông cừu siêu ấm, khóa zip chống gỉ, đủ size"
        },
        cosmetics: {
            id: "SKU_SERUM_03",
            name: "Serum Niacinamide 10% Dưỡng Trắng Thu Nhỏ Lỗ Chân Lông",
            price: 189000,
            discount: 30,
            persona: "HA_MY",
            tone: "FRIENDLY_REVIEW",
            category: "Mỹ Phẩm & Chăm Sóc Da",
            features: "Niacinamide 10% + Zinc 1%, kiểm soát dầu thừa, làm mờ thâm dưỡng sáng dịu nhẹ, không cồn"
        },
        headphone: {
            id: "SKU_HEADPHONE_04",
            name: "X12 Tai Nghe Retro Bluetooth [Tặng Kèm 3 Quà Tặng]",
            price: 340000,
            discount: 41,
            persona: "MINH_QUAN",
            tone: "ELEGANT_LUXURY",
            category: "Thiết Bị Công Nghệ",
            features: "Thiết kế phong cách retro cổ điển, màng loa dynamic bass ấm, thời lượng pin 30h, tặng kèm quà"
        },
        home: {
            id: "SKU_AIRFRYER_05",
            name: "Nồi Chiên Không Dầu 5L Đa Năng Thế Hệ Mới",
            price: 899000,
            discount: 25,
            persona: "MINH_QUAN",
            tone: "FAST_CLEARANCE",
            category: "Đồ Gia Dụng Thông Minh",
            features: "Dung tích 5L đủ cho cả gia đình, công nghệ 360 hot air, 8 chế độ nấu, tự ngắt điện an toàn"
        }
    };

    const p = presets[presetType];
    if (!p) return;

    activeProductId = p.id;
    document.getElementById('aiProdName').value = p.name;
    document.getElementById('aiProdPrice').value = p.price;
    document.getElementById('aiProdDiscount').value = p.discount;
    document.getElementById('aiProdFeatures').value = p.features;

    const visualNameEl = document.getElementById('aiProdVisualName');
    const catBadgeEl = document.getElementById('aiProdCategoryBadge');
    if (visualNameEl) visualNameEl.innerText = p.name;
    if (catBadgeEl) catBadgeEl.innerText = `${p.category || 'Sản Phẩm'} · Visual Anchor`;

    const miniTitle = document.getElementById('previewProdMiniTitle');
    const miniPrice = document.getElementById('previewProdMiniPrice');
    if (miniTitle) miniTitle.innerText = p.name;
    if (miniPrice) miniPrice.innerText = `${(p.price * (100 - p.discount) / 100).toLocaleString('vi-VN')}đ`;

    selectPersona(p.persona);
    selectTone(p.tone);

    // Tự động biên dịch toàn bộ 4 Prompt và 4 Kịch bản theo sản phẩm mới
    await generateThinkZeroCampaign();
    showToast(`⚡ Đã nạp mẫu "${p.name}" & tự động biên dịch Prompt theo sản phẩm mới!`);
}

// 🎬 Auto-load real human MC video samples for current product
async function loadSampleRealVideos() {
    const sampleList = [
        { seg: 1, name: 'video1.mp4', url: '/assets/videos/video1.mp4', duration: 5.0 },
        { seg: 2, name: '1.mp4', url: '/assets/videos/1.mp4', duration: 6.0 },
        { seg: 3, name: '2.mp4', url: '/assets/videos/2.mp4', duration: 5.5 },
        { seg: 4, name: '3.mp4', url: '/assets/videos/3.mp4', duration: 4.5 }
    ];

    if (!multiProductStore[activeProductId]) {
        multiProductStore[activeProductId] = { videos: {} };
    }
    if (!multiProductStore[activeProductId].videos) {
        multiProductStore[activeProductId].videos = {};
    }

    for (const item of sampleList) {
        try {
            const res = await fetch(item.url);
            if (res.ok) {
                const blob = await res.blob();
                const vItem = {
                    name: item.name,
                    url: URL.createObjectURL(blob),
                    duration: item.duration,
                    layout: 'FULL_SCREEN',
                    blob: blob
                };
                uploadedVideos[item.seg] = vItem;
                multiProductStore[activeProductId].videos[item.seg] = vItem;

                if (typeof saveVideoBlob === 'function') {
                    await saveVideoBlob(`video_${activeProductId}_seg_${item.seg}`, blob, {
                        name: item.name,
                        duration: item.duration,
                        layout: 'FULL_SCREEN'
                    });
                    // Also save generic for fallback
                    await saveVideoBlob(`segment_video_${item.seg}`, blob, {
                        name: item.name,
                        duration: item.duration,
                        layout: 'FULL_SCREEN'
                    });
                }

                const statusEl = document.getElementById(`video-status-${item.seg}`);
                if (statusEl) {
                    statusEl.innerText = `✓ ${item.name} (${item.duration}s)`;
                    statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
                }
                const sel = document.getElementById(`layout-select-${item.seg}`);
                if (sel) sel.value = 'FULL_SCREEN';
            }
        } catch (e) {
            console.warn('Could not load sample video:', e);
        }
    }
    previewSegment(1);
    showToast(`✨ Đã nạp 4 Video cho sản phẩm đang chọn!`);
}

function selectPersona(persona) {
    selectedPersona = persona;
    ['MAI_LINH', 'HA_MY', 'MINH_QUAN', 'DUC_ANH'].forEach(p => {
        const btn = document.getElementById(`btnPersona-${p}`);
        if (btn) {
            if (p === persona) {
                btn.className = 'p-2.5 rounded-xl border border-purple-500/60 bg-purple-950/60 text-purple-200 text-left transition-all font-bold shadow-md';
            } else {
                btn.className = 'p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all font-bold';
            }
        }
    });
    generateThinkZeroCampaign();
}

function selectTone(tone) {
    selectedTone = tone;
    ['VIRAL_GENZ', 'ELEGANT_LUXURY', 'FAST_CLEARANCE', 'FRIENDLY_REVIEW'].forEach(t => {
        const btn = document.getElementById(`btnTone-${t}`);
        if (btn) {
            if (t === tone) {
                btn.className = 'p-2.5 rounded-xl border border-brand-500/50 bg-brand-500/20 text-brand-300 text-left transition-all font-bold shadow-md';
            } else {
                btn.className = 'p-2.5 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-left hover:border-slate-600 transition-all font-bold';
            }
        }
    });
    generateThinkZeroCampaign();
}

async function changeSegmentLayout(segmentIndex) {
    const sel = document.getElementById(`layout-select-${segmentIndex}`);
    if (!sel) return;
    const newLayout = sel.value;

    if (uploadedVideos[segmentIndex]) {
        uploadedVideos[segmentIndex].layout = newLayout;
        if (uploadedVideos[segmentIndex].blob && typeof saveVideoBlob === 'function') {
            await saveVideoBlob(`video_${activeProductId}_seg_${segmentIndex}`, uploadedVideos[segmentIndex].blob, {
                name: uploadedVideos[segmentIndex].name,
                layout: newLayout,
                duration: uploadedVideos[segmentIndex].duration
            });
        }
    }
    previewSegment(segmentIndex);
}

async function generateThinkZeroCampaign() {
    const name = document.getElementById('aiProdName')?.value || 'Áo Polo Thể Thao';
    const price = parseFloat(document.getElementById('aiProdPrice')?.value || '299999');
    const discount = parseInt(document.getElementById('aiProdDiscount')?.value || '53');
    const features = document.getElementById('aiProdFeatures')?.value || '';

    const btn = document.getElementById('btnGenerate');
    if (btn) {
        btn.disabled = true;
        btn.style.pointerEvents = 'none';
        btn.style.opacity = '0.7';
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>ĐANG ĐỒNG BỘ PROMPT & KỊCH BẢN...</span>';
    }

    try {
        const res = await fetch('/api/campaign/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_name: name,
                price: price,
                discount_percent: discount,
                tone: selectedTone,
                persona: selectedPersona,
                key_features: features
            })
        });

        if (res.ok) {
            const data = await res.json();
            currentCampaignPlan = data;
            if (multiProductStore[activeProductId]) {
                multiProductStore[activeProductId].plan = data;
            }
            renderGeneratedCampaign(data);
        }
    } catch (e) {
        console.error('Failed to generate campaign:', e);
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.style.pointerEvents = 'auto';
            btn.style.opacity = '1';
            btn.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i> <span>1-CLICK TẠO KỊCH BẢN & PROMPT ĐỒNG BỘ</span>';
        }
    }
}

function renderGeneratedCampaign(plan) {
    if (!plan || !plan.segments) return;

    plan.segments.forEach((seg, idx) => {
        const i = idx + 1;
        const inputEl = document.getElementById(`script-${i}`);
        const promptEl = document.getElementById(`prompt-${i}`);
        const titleEl = document.getElementById(`title-${i}`);
        const layoutSel = document.getElementById(`layout-select-${i}`);
        const videoStatusEl = document.getElementById(`video-status-${i}`);

        if (inputEl) inputEl.value = seg.script_vietnamese;
        if (promptEl) promptEl.innerText = seg.veo3_prompt;
        if (titleEl) {
            titleEl.innerText = `${seg.title} (⏱️ ${seg.recommended_duration_s}s)`;
        }
        if (layoutSel && seg.broll_layout) {
            layoutSel.value = seg.broll_layout;
        }

        if (seg.video_file_name && seg.video_url) {
            uploadedVideos[i] = {
                name: seg.video_file_name,
                url: seg.video_url,
                duration: seg.recommended_duration_s,
                layout: seg.broll_layout || 'FULL_SCREEN'
            };
            if (videoStatusEl) {
                videoStatusEl.innerText = `✓ ${seg.video_file_name} (${seg.recommended_duration_s}s)`;
                videoStatusEl.className = "text-[11px] text-emerald-400 font-mono font-bold";
            }
        } else {
            delete uploadedVideos[i];
            if (videoStatusEl) {
                videoStatusEl.innerText = `🤖 MC Ảo trực tiếp (${seg.recommended_duration_s}s)`;
                videoStatusEl.className = "text-[11px] text-slate-400 font-mono";
            }
        }
    });

    previewSegment(1);
}

function copyPromptText(segmentIndex) {
    const el = document.getElementById(`prompt-${segmentIndex}`);
    if (el) {
        navigator.clipboard.writeText(el.innerText).then(() => {
            showToast(`📋 Đã copy Prompt Veo 3 cho Phân đoạn ${segmentIndex}!`);
        });
    }
}

function copyAllPrompts() {
    let fullText = "=== PROMPTS VEO 3 TẠO VIDEO LIVESTREAM (PERSONA LOCKED) ===\n\n";
    for (let i = 1; i <= 4; i++) {
        const title = document.getElementById(`title-${i}`)?.innerText || `Phân đoạn ${i}`;
        const pText = document.getElementById(`prompt-${i}`)?.innerText || '';
        fullText += `[${title}]\n${pText}\n\n`;
    }
    navigator.clipboard.writeText(fullText).then(() => {
        showToast("📋 Đã sao chép toàn bộ 4 Prompt Veo 3 vào bộ nhớ đệm!");
    });
}

// Drag & Drop handlers for Video Upload
function handleDragOver(e) {
    e.preventDefault();
    e.currentTarget.classList.add('dropzone-active');
}

function handleDragLeave(e, segmentIndex) {
    e.currentTarget.classList.remove('dropzone-active');
}

function handleDropVideo(e, segmentIndex) {
    e.preventDefault();
    e.currentTarget.classList.remove('dropzone-active');
    const files = e.dataTransfer?.files;
    if (files && files.length > 0) {
        processVideoFile(segmentIndex, files[0]);
    }
}

function handleManualVideoUpload(segmentIndex, event) {
    const file = event.target.files?.[0];
    if (file) {
        processVideoFile(segmentIndex, file);
    }
    // Reset input so re-selecting same file triggers change
    event.target.value = '';
}

async function uploadSingleVideoToServer(prodId, segmentIndex, file) {
    if (!file) return null;
    return new Promise((resolve) => {
        const segmentTagMap = { 1: 'hook', 2: 'closeup', 3: 'tryon', 4: 'cta' };
        const segTag = segmentTagMap[segmentIndex] || 'hook';
        const cleanName = (file.name || `video_${segmentIndex}.mp4`).replace(/[^a-zA-Z0-9._-]/g, '_');
        const filename = `seg_${segmentIndex}_${cleanName}`;

        const reader = new FileReader();
        reader.onload = async () => {
            try {
                const res = await fetch('/api/tiktok/products/vault/upload_video', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        product_id: prodId,
                        video_base64: reader.result,
                        filename: filename,
                        segment_tag: segTag
                    })
                });
                if (res.ok) {
                    const data = await res.json();
                    if (data.video_url) {
                        resolve(data.video_url);
                        return;
                    }
                }
            } catch (e) {
                console.warn('[Studio] Server video upload error:', e);
            }
            resolve(null);
        };
        reader.onerror = () => resolve(null);
        reader.readAsDataURL(file);
    });
}

function processVideoFile(segmentIndex, file) {
    if (!file) return;

    const objectUrl = URL.createObjectURL(file);
    const sel = document.getElementById(`layout-select-${segmentIndex}`);
    const layout = sel ? sel.value : 'FULL_SCREEN';
    const duration = segmentIndex === 2 ? 5.0 : (segmentIndex === 3 ? 4.5 : 3.5);

    const vItem = {
        name: file.name,
        url: objectUrl,
        duration: duration,
        layout: layout,
        blob: file
    };

    uploadedVideos[segmentIndex] = vItem;

    if (!multiProductStore[activeProductId]) {
        multiProductStore[activeProductId] = { videos: {} };
    }
    if (!multiProductStore[activeProductId].videos) {
        multiProductStore[activeProductId].videos = {};
    }
    multiProductStore[activeProductId].videos[segmentIndex] = vItem;

    // 1. Instant UI update & Toast (0ms latency)
    const statusEl = document.getElementById(`video-status-${segmentIndex}`);
    if (statusEl) {
        statusEl.innerText = `✓ ${file.name} (Auto-Trim ${duration}s)`;
        statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
    }

    showToast(`🎬 Đã nạp video cho [${activeProductId}] Phân đoạn ${segmentIndex}: ${file.name}`);

    // 2. Play immediately in local 9:16 preview monitor
    previewSegment(segmentIndex);

    // 3. Background Async Storage (Non-blocking)
    setTimeout(async () => {
        if (typeof saveVideoBlob === 'function') {
            try {
                await saveVideoBlob(`video_${activeProductId}_seg_${segmentIndex}`, file, {
                    name: file.name,
                    layout: layout,
                    duration: duration
                });
                await saveVideoBlob(`segment_video_${segmentIndex}`, file, {
                    name: file.name,
                    layout: layout,
                    duration: duration
                });
            } catch (e) {}
        }

        // Upload in background to server vault if possible
        try {
            const srvUrl = await uploadSingleVideoToServer(activeProductId, segmentIndex, file);
            if (srvUrl) {
                vItem.server_url = srvUrl;
                if (multiProductStore[activeProductId]?.videos?.[segmentIndex]) {
                    multiProductStore[activeProductId].videos[segmentIndex].server_url = srvUrl;
                }
            }
        } catch (e) {}
    }, 10);
}

function previewSegment(segmentIndex) {
    const scriptText = document.getElementById(`script-${segmentIndex}`)?.value || '';
    const subtitleEl = document.getElementById('previewSubtitleText');
    const badgeEl = document.getElementById('previewSegBadge');

    if (subtitleEl) subtitleEl.innerText = `"${scriptText}"`;
    if (badgeEl) badgeEl.innerText = `Phân Đoạn ${segmentIndex}`;

    // Highlight active card border
    for (let i = 1; i <= 4; i++) {
        const card = document.getElementById(`seg-card-${i}`);
        if (card) {
            if (i === segmentIndex) {
                card.className = 'p-3.5 rounded-xl bg-dark-950 border-2 border-purple-500/80 shadow-lg space-y-2.5 transition-all';
            } else {
                card.className = 'p-3.5 rounded-xl bg-dark-950 border border-dark-800 space-y-2.5 transition-all';
            }
        }
    }

    const canvasEl = document.getElementById('studio-mc-canvas');
    const liveVideo = document.getElementById('studio-live-video');
    const pipContainer = document.getElementById('studio-pip-container');
    const pipVideo = document.getElementById('studio-pip-video');

    const sel = document.getElementById(`layout-select-${segmentIndex}`);
    const chosenLayout = sel ? sel.value : (uploadedVideos[segmentIndex]?.layout || 'FULL_SCREEN');

    const vItem = uploadedVideos[segmentIndex];
    const stateMock = {
        current_segment_index: segmentIndex,
        current_segment_title: document.getElementById(`title-${segmentIndex}`)?.innerText || `Phân đoạn ${segmentIndex}`,
        current_segment_video_url: vItem ? vItem.url : null,
        current_segment_broll_layout: chosenLayout
    };

    if (typeof LiveLayoutEngine !== 'undefined') {
        LiveLayoutEngine.apply({
            canvasEl: canvasEl,
            videoEl: liveVideo,
            pipContainer: pipContainer,
            pipVideoEl: pipVideo,
            bubbleEl: subtitleEl
        }, stateMock, uploadedVideos, { forceVideoMode: true });
    }

    // Direct playback guarantee for newly dropped video
    if (vItem && vItem.url && liveVideo && chosenLayout === 'FULL_SCREEN') {
        liveVideo.classList.remove('hidden');
        liveVideo.style.display = 'block';
        liveVideo.muted = isStudioVideoMuted;
        liveVideo.volume = studioVideoVolumeLevel;
        if (liveVideo.src !== vItem.url) {
            liveVideo.src = vItem.url;
            liveVideo.currentTime = 0;
            liveVideo.load();
        }
        liveVideo.play().catch(e => console.warn('[StudioPreview] Video play:', e));
    }
}

// 🛍️ 1-Click Zero-Input TikTok Shop Showcase Auto-Sync
async function syncTikTokShowcase() {
    const targetInput = document.getElementById('tiktokShopTarget');
    const target = targetInput ? targetInput.value.trim() : '@scmd_pro';
    const btn = document.getElementById('btnSyncShowcase');

    if (btn) {
        btn.disabled = true;
        btn.style.pointerEvents = 'none';
        btn.style.opacity = '0.7';
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>Đang cào...</span>';
    }

    try {
        const res = await fetch('/api/tiktok/showcase/sync', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username: target,
                tone: selectedTone,
                persona: selectedPersona
            })
        });

        if (res.ok) {
            const data = await res.json();
            syncedShowcaseProducts = data.products || [];

            // Initialize or refresh multiProductStore with new plans
            syncedShowcaseProducts.forEach(p => {
                multiProductStore[p.product_id] = {
                    info: p,
                    plan: p.plan,
                    videos: multiProductStore[p.product_id]?.videos || { 1: null, 2: null, 3: null, 4: null }
                };
            });

            renderShowcasePills(syncedShowcaseProducts);
            if (syncedShowcaseProducts.length > 0) {
                selectShowcaseProduct(syncedShowcaseProducts[0].product_id);
            }
            if (data.warning) {
                showToast(`⚠️ ${data.warning}`);
            } else {
                showToast(`🎉 Đã đồng bộ ${syncedShowcaseProducts.length} sản phẩm & lưu trữ ảnh thật vào Kho!`);
            }
        } else {
            showToast('⚠️ Không thể tải ảnh trực tiếp từ TikTok. Đang dùng danh mục dự phòng hoặc bạn có thể tải ảnh từ máy.');
        }
    } catch(e) {
        console.error('Showcase sync error:', e);
        showToast('⚠️ Lỗi kết nối đồng bộ TikTok Showcase.');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.style.pointerEvents = 'auto';
            btn.style.opacity = '1';
            btn.innerHTML = '<i class="fa-solid fa-cloud-arrow-down"></i> <span>Đồng Bộ</span>';
        }
    }
}

function renderShowcasePills(products) {
    const container = document.getElementById('showcaseProductPills');
    if (!container) return;

    if (!products || products.length === 0) {
        container.classList.add('hidden');
        return;
    }

    container.classList.remove('hidden');
    container.innerHTML = `
        <span class="text-[10px] text-slate-400 font-bold w-full mb-1">Giỏ Hàng TikTok (${products.length} SP):</span>
    ` + products.map((p, idx) => `
        <button type="button" onclick="selectShowcaseProduct('${p.product_id}')" id="pill-showcase-${p.product_id}" class="px-2.5 py-1 rounded-lg border text-xs font-bold transition-all ${idx === 0 ? 'bg-sky-950/80 border-sky-500/80 text-sky-200' : 'bg-dark-900 border-dark-700 text-slate-400 hover:border-slate-500'}">
            #${idx + 1} ${p.name.substring(0, 16)}...
        </button>
    `).join('');
}

async function selectShowcaseProduct(productId) {
    // 1. Save currently active product's edited scripts before switching
    if (activeProductId && multiProductStore[activeProductId]) {
        multiProductStore[activeProductId].currentScripts = {
            1: document.getElementById('script-1')?.value || '',
            2: document.getElementById('script-2')?.value || '',
            3: document.getElementById('script-3')?.value || '',
            4: document.getElementById('script-4')?.value || '',
        };
    }

    activeProductId = productId;
    const p = syncedShowcaseProducts.find(item => item.product_id === productId) || (multiProductStore[productId] ? multiProductStore[productId].info : null);
    if (!p) return;

    // 2. Highlight active pill
    syncedShowcaseProducts.forEach(item => {
        const btn = document.getElementById(`pill-showcase-${item.product_id}`);
        if (btn) {
            if (item.product_id === productId) {
                btn.className = 'px-2.5 py-1 rounded-lg border text-xs font-bold transition-all bg-sky-950/80 border-sky-500/80 text-sky-200 shadow-sm';
            } else {
                btn.className = 'px-2.5 py-1 rounded-lg border text-xs font-bold transition-all bg-dark-900 border-dark-700 text-slate-400 hover:border-slate-500';
            }
        }
    });

    // 3. Populate product inputs and visual anchors
    document.getElementById('aiProdName').value = p.name;
    document.getElementById('aiProdPrice').value = p.base_price_vnd;
    document.getElementById('aiProdDiscount').value = p.discount_percent;
    document.getElementById('aiProdFeatures').value = p.features || p.name;

    const thumbEl = document.getElementById('aiProdThumbnail');
    const visualNameEl = document.getElementById('aiProdVisualName');
    const catBadgeEl = document.getElementById('aiProdCategoryBadge');
    const vaultLocEl = document.getElementById('vaultLocationText');
    const vaultStatusEl = document.getElementById('vaultSyncStatusText');

    if (thumbEl && p.thumbnail_url) thumbEl.src = p.thumbnail_url;
    if (visualNameEl) visualNameEl.innerText = p.name;
    if (catBadgeEl) catBadgeEl.innerText = `${p.category || 'Thời Trang'} · Visual Anchor`;
    if (vaultLocEl) {
        const slug = p.name.toLowerCase().replace(/[^a-z0-9]+/g, '_').substring(0, 16);
        vaultLocEl.innerText = `data/products_vault/${p.product_id}_${slug}/`;
    }
    if (vaultStatusEl) vaultStatusEl.innerText = '✓ Đã Lưu Cục Bộ';
    loadVaultGalleryStrip(productId);
    loadVaultVideosForProduct(productId);

    // 4. Sync Mini Card on 9:16 Monitor
    const miniTitle = document.getElementById('previewProdMiniTitle');
    const miniPrice = document.getElementById('previewProdMiniPrice');
    const miniImg = document.getElementById('previewProdMiniImg');
    if (miniTitle) miniTitle.innerText = p.name;
    if (miniPrice) miniPrice.innerText = `${p.price_vnd.toLocaleString('vi-VN')}đ`;
    if (miniImg && p.thumbnail_url) miniImg.src = p.thumbnail_url;

    // 5. Always compile or render campaign segments strictly matching the new product
    if (multiProductStore[productId]?.plan && multiProductStore[productId].plan.product_name === p.name) {
        renderGeneratedCampaign(multiProductStore[productId].plan);
    } else {
        await generateThinkZeroCampaign();
    }

    if (multiProductStore[productId]?.currentScripts) {
        for (let i = 1; i <= 4; i++) {
            const inputEl = document.getElementById(`script-${i}`);
            if (inputEl && multiProductStore[productId].currentScripts[i]) {
                inputEl.value = multiProductStore[productId].currentScripts[i];
            }
        }
    }

    // 6. Restore 4 videos for this specific product
    if (!multiProductStore[productId]) {
        multiProductStore[productId] = { videos: {} };
    }
    uploadedVideos = multiProductStore[productId].videos || { 1: null, 2: null, 3: null, 4: null };

    for (let i = 1; i <= 4; i++) {
        const statusEl = document.getElementById(`video-status-${i}`);
        const sel = document.getElementById(`layout-select-${i}`);
        
        // Try to restore from memory or IndexedDB
        let vItem = uploadedVideos[i];
        if (!vItem && typeof getVideoBlob === 'function') {
            try {
                const item = await getVideoBlob(`video_${productId}_seg_${i}`);
                if (item && item.blob) {
                    vItem = {
                        name: item.meta?.name || `video_${productId}_seg_${i}.mp4`,
                        url: URL.createObjectURL(item.blob),
                        duration: item.meta?.duration || 5.0,
                        layout: item.meta?.layout || 'FULL_SCREEN',
                        blob: item.blob
                    };
                    uploadedVideos[i] = vItem;
                    multiProductStore[productId].videos[i] = vItem;
                }
            } catch (e) {
                console.warn('Could not restore video from DB:', e);
            }
        }

        if (vItem) {
            if (statusEl) {
                statusEl.innerText = `✓ ${vItem.name} (${vItem.duration}s)`;
                statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
            }
            if (sel && vItem.layout) sel.value = vItem.layout;
        } else {
            if (statusEl) {
                statusEl.innerText = 'Chưa có video (Kéo thả hoặc nạp mẫu)';
                statusEl.className = 'text-[11px] text-slate-500 font-mono';
            }
        }
    }

    previewSegment(1);
}

async function applyAllToLive() {
    const buttons = document.querySelectorAll('button[onclick="applyAllToLive()"]');
    buttons.forEach(btn => {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>ĐANG ĐỒNG BỘ TOÀN BỘ VÀO PHÒNG LIVE...</span>';
    });

    // 1. Save currently active product's edited scripts
    if (activeProductId && multiProductStore[activeProductId]) {
        multiProductStore[activeProductId].currentScripts = {
            1: document.getElementById('script-1')?.value || '',
            2: document.getElementById('script-2')?.value || '',
            3: document.getElementById('script-3')?.value || '',
            4: document.getElementById('script-4')?.value || '',
        };
    }

    // 2. Build multi-product synchronization payload
    const formBasePrice = parseFloat(document.getElementById('aiProdPrice')?.value || '299999');
    const formDiscount = parseInt(document.getElementById('aiProdDiscount')?.value || '0');
    const formSalePrice = Math.round(formBasePrice * (100 - formDiscount) / 100);

    const productsPayload = [];
    const prodsToSync = syncedShowcaseProducts.length > 0 ? syncedShowcaseProducts : [
        {
            product_id: activeProductId,
            name: document.getElementById('aiProdName')?.value || 'Áo Polo Thể Thao',
            base_price_vnd: formBasePrice,
            price_vnd: formSalePrice,
            discount_percent: formDiscount,
            features: document.getElementById('aiProdFeatures')?.value || '',
            category: 'Thời Trang Nam'
        }
    ];

    for (const p of prodsToSync) {
        const pStore = multiProductStore[p.product_id] || {};
        const pVideos = pStore.videos || {};
        const pScripts = pStore.currentScripts || {};

        const segments = [];
        for (let i = 1; i <= 4; i++) {
            let scriptText = pScripts[i];
            if (!scriptText && p.plan?.segments?.[i - 1]) {
                scriptText = p.plan.segments[i - 1].script_vietnamese;
            }
            if (!scriptText) {
                scriptText = document.getElementById(`script-${i}`)?.value || '';
            }

            const title = p.plan?.segments?.[i - 1]?.title || document.getElementById(`title-${i}`)?.innerText || `Phân đoạn ${i}`;
            const vItem = pVideos[i];

            let effectiveVideoUrl = vItem?.server_url || vItem?.url || null;
            // If it is a local blob URL, upload to server now
            if (vItem && vItem.blob && (!effectiveVideoUrl || effectiveVideoUrl.startsWith('blob:'))) {
                const uploadedUrl = await uploadSingleVideoToServer(p.product_id, i, vItem.blob);
                if (uploadedUrl) {
                    effectiveVideoUrl = uploadedUrl;
                    vItem.url = uploadedUrl;
                    vItem.server_url = uploadedUrl;
                }
            }

            // Never send dead blob: URLs to server
            if (effectiveVideoUrl && effectiveVideoUrl.startsWith('blob:')) {
                effectiveVideoUrl = null;
            }

            segments.push({
                segment_index: i,
                title: title,
                script_text: scriptText,
                duration_s: vItem?.duration || (i === 2 ? 5.0 : (i === 3 ? 4.5 : 3.5)),
                video_clip_id: vItem ? `clip_${p.product_id}_seg_${i}` : null,
                video_url: effectiveVideoUrl,
                broll_layout: vItem?.layout || 'FULL_SCREEN'
            });
        }

        const basePrice = p.base_price_vnd !== undefined ? p.base_price_vnd : formBasePrice;
        const discountPct = p.discount_percent !== undefined ? p.discount_percent : formDiscount;
        const salePrice = p.price_vnd !== undefined ? p.price_vnd : Math.round(basePrice * (100 - discountPct) / 100);

        productsPayload.push({
            product_id: p.product_id,
            name: p.name,
            price: basePrice,
            price_vnd: salePrice,
            discount_percent: discountPct,
            category: p.category || 'Thời Trang Nam',
            features: p.features || p.name,
            thumbnail_url: p.thumbnail_url || '/assets/images/polo.jpg',
            segments: segments
        });
    }

    try {
        // Multi-Product Sync API
        const resMulti = await fetch('/api/timeline/multi_product_sync', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                products: productsPayload,
                active_product_id: activeProductId
            })
        });

        // Single timeline sync for backward compatibility
        const currentActiveSegs = productsPayload.find(p => p.product_id === activeProductId)?.segments || [];
        await fetch('/api/timeline/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_name: document.getElementById('aiProdName')?.value || 'Áo Polo Thể Thao',
                price: formBasePrice,
                discount_percent: formDiscount,
                segments: currentActiveSegs
            })
        });

        if (resMulti.ok) {
            showToast("🚀 ĐÃ ĐỒNG BỘ TOÀN BỘ KỊCH BẢN & VIDEO VÀO PHÒNG LIVE!");
            // Auto setup OBS 9:16 Scene & Browser Source
            try {
                await fetch('/api/obs/auto_setup', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({})
                });
            } catch (e) {}

            setTimeout(() => {
                window.location.href = '/?live_started=1';
            }, 600);
        } else {
            showToast("❌ Lỗi đồng bộ máy chủ!");
        }
    } catch (e) {
        console.error('Failed to sync multi-product timeline:', e);
        showToast("❌ Lỗi kết nối: Vui lòng thử lại!");
    } finally {
        buttons.forEach(btn => {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-rocket"></i> <span>ĐỒNG BỘ TOÀN BỘ VÀO PHÒNG LIVE</span>';
        });
        updateStudioReadinessChecklist();
    }
}

async function updateStudioReadinessChecklist() {
    try {
        const res = await fetch('/api/preflight/check');
        if (!res.ok) return;
        const data = await res.json();
        const scoreBadge = document.getElementById('readinessScore');
        const container = document.getElementById('readinessChecklistItems');
        if (!container || !data.checks) return;

        container.innerHTML = data.checks.map(c => `
            <div class="flex items-center gap-1.5 ${c.ok ? 'text-emerald-400' : 'text-amber-400'}">
                <i class="fa-solid ${c.ok ? 'fa-check' : 'fa-triangle-exclamation'}"></i>
                <span class="truncate">${c.label} ${!c.ok && c.hint ? `<span class="text-[9px] text-slate-400">(${c.hint})</span>` : ''}</span>
            </div>
        `).join('');

        if (scoreBadge) {
            if (data.all_clear) {
                scoreBadge.textContent = '100% SẴN SÀNG';
                scoreBadge.className = 'text-emerald-400 font-mono font-extrabold';
            } else {
                scoreBadge.textContent = 'CẦN LƯU Ý';
                scoreBadge.className = 'text-amber-400 font-mono font-extrabold';
            }
        }
    } catch (e) {
        console.warn('[Studio] Readiness check error:', e);
    }
}

function showToast(msg) {
    const toast = document.getElementById('studioToast');
    const msgEl = document.getElementById('toastMsg');
    if (toast && msgEl) {
        msgEl.innerText = msg;
        toast.style.opacity = '1';
        toast.style.pointerEvents = 'auto';
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.pointerEvents = 'none';
        }, 3000);
    }
}

async function handleProductImageUpload(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;

    const prodId = activeProductId || 'SKU_POLO_01';
    const reader = new FileReader();

    reader.onload = async function(e) {
        const base64Data = e.target.result;
        try {
            const res = await fetch('/api/tiktok/products/vault/upload_image', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    product_id: prodId,
                    image_base64: base64Data
                })
            });
            const data = await res.json();
            if (data.status === 'success') {
                const newUrl = data.image_url;
                const thumbEl = document.getElementById('aiProdThumbnail');
                const miniImg = document.getElementById('previewProdMiniImg');
                if (thumbEl) thumbEl.src = newUrl;
                if (miniImg) miniImg.src = newUrl;

                // Update store
                if (multiProductStore[prodId]) {
                    multiProductStore[prodId].info.thumbnail_url = newUrl;
                }
                const p = syncedShowcaseProducts.find(item => item.product_id === prodId);
                if (p) p.thumbnail_url = newUrl;

                showToast('✓ Đã tải ảnh bìa thành công!');
                // Re-fetch vault details to refresh gallery strip
                loadVaultGalleryStrip(prodId);
            } else {
                showToast('❌ Lỗi tải ảnh: ' + (data.message || 'Thất bại'));
            }
        } catch(err) {
            console.error('Image upload failed:', err);
            showToast('❌ Lỗi kết nối khi tải ảnh.');
        }
    };
    reader.readAsDataURL(file);
}

async function handleMultiGalleryUpload(event) {
    const files = event.target.files;
    if (!files || files.length === 0) return;
    const prodId = currentActiveShowcaseProductId || 'SKU_POLO_01';
    
    showToast(`Đang nạp ${files.length} ảnh thật vào Kho Sản Phẩm...`);

    const readAsBase64 = (f) => new Promise((resolve, reject) => {
        const r = new FileReader();
        r.onload = () => resolve(r.result);
        r.onerror = reject;
        r.readAsDataURL(f);
    });

    try {
        const base64List = await Promise.all(Array.from(files).map(readAsBase64));
        const res = await fetch('/api/tiktok/products/vault/upload_gallery', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_id: prodId,
                images: base64List
            })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showToast(`🎉 Đã lưu toàn bộ ${data.total_saved} ảnh thật vào Kho Sản Phẩm!`);
            loadVaultGalleryStrip(prodId);
        } else {
            showToast('❌ Lỗi: ' + (data.message || 'Không thể lưu bộ ảnh'));
        }
    } catch(e) {
        console.error('Multi upload error:', e);
        showToast('❌ Lỗi nạp bộ ảnh: ' + e);
    }
}

async function loadVaultGalleryStrip(productId) {
    const strip = document.getElementById('productGalleryStrip');
    const badge = document.getElementById('galleryCountBadge');
    if (!strip) return;

    try {
        const res = await fetch(`/api/tiktok/products/vault/${productId}`);
        if (res.ok) {
            const data = await res.json();
            const vaultData = data.vault || data;
            const images = vaultData.gallery_images || [];
            if (badge) badge.innerText = `${images.length} ảnh`;
            
            if (images.length === 0) {
                strip.innerHTML = '<span class="text-[10px] text-slate-500 italic">Chưa có ảnh gallery. Bấm "Tải Toàn Bộ Ảnh Thật" để bổ sung.</span>';
                return;
            }

            strip.innerHTML = images.map((imgName, i) => {
                const fname = imgName.replace('images/', '');
                const imgUrl = `/api/vault/image/${productId}/${fname}?t=${Date.now()}`;
                const label = i === 0 ? 'Ảnh Chính' : `Góc ${i}`;
                return `
                    <div class="relative group flex-shrink-0 cursor-pointer text-center" onclick="setPrimaryFromGallery('${productId}', '${fname}')" title="Bấm để đặt làm ảnh chính">
                        <img src="${imgUrl}" class="w-11 h-11 rounded-md object-cover border border-dark-700 group-hover:border-sky-400 transition-all shadow-sm">
                        <div class="text-[8px] text-slate-400 font-mono mt-0.5">${label}</div>
                    </div>
                `;
            }).join('');
        }
    } catch(e) {
        console.warn('Failed to load vault gallery:', e);
    }
}

function setPrimaryFromGallery(productId, filename) {
    const newUrl = `/api/vault/image/${productId}/${filename}?t=${Date.now()}`;
    const thumbEl = document.getElementById('aiProdThumbnail');
    const miniImg = document.getElementById('previewProdMiniImg');
    if (thumbEl) thumbEl.src = newUrl;
    if (miniImg) miniImg.src = newUrl;
    showToast(`✓ Đã chọn ${filename} làm góc hiển thị chính.`);
}

function copyVaultPath() {
    const textEl = document.getElementById('vaultLocationText');
    if (textEl && textEl.innerText) {
        navigator.clipboard.writeText(textEl.innerText).then(() => {
            showToast('📋 Đã sao chép đường dẫn thư mục: ' + textEl.innerText);
        }).catch(() => {
            showToast('Thư mục: ' + textEl.innerText);
        });
    }
}

// =========================================================
// 🎬 NEW v4.6.0: PRODUCT VAULT VIDEO INGRESS & SMART MAPPER
// =========================================================

async function handleProductVaultVideoUpload(event) {
    const files = event.target.files;
    if (!files || files.length === 0) return;
    const prodId = activeProductId || 'SKU_POLO_01';

    showToast(`Đang tải ${files.length} video vào Kho Sản Phẩm (Vault)...`);

    const readAsBase64 = (f) => new Promise((resolve, reject) => {
        const r = new FileReader();
        r.onload = () => resolve(r.result);
        r.onerror = reject;
        r.readAsDataURL(f);
    });

    let uploadedCount = 0;
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        try {
            const b64 = await readAsBase64(file);
            const res = await fetch('/api/tiktok/products/vault/upload_video', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    product_id: prodId,
                    video_base64: b64,
                    filename: file.name
                })
            });
            const data = await res.json();
            if (data.status === 'success') {
                uploadedCount++;
            } else {
                console.warn(`Failed to upload ${file.name}:`, data.message);
            }
        } catch (e) {
            console.error(`Error uploading video ${file.name}:`, e);
        }
    }

    if (uploadedCount > 0) {
        showToast(`🎉 Đã lưu ${uploadedCount} video thật vào Kho Sản Phẩm!`);
        await loadVaultVideosForProduct(prodId);
        await autoMapVaultVideosToSegments();
    } else {
        showToast('❌ Không thể tải video vào kho. Vui lòng thử lại.');
    }
}

async function loadVaultVideosForProduct(productId) {
    const strip = document.getElementById('productVaultVideoStrip');
    const badge = document.getElementById('vaultVideoCountBadge');
    if (!strip) return;

    try {
        const res = await fetch(`/api/tiktok/products/vault/${productId}/videos`);
        if (res.ok) {
            const data = await res.json();
            const videos = data.videos || [];
            if (badge) badge.innerText = `${videos.length} video`;

            if (videos.length === 0) {
                strip.innerHTML = '<span class="text-[10px] text-slate-500 italic">Chưa có video trong kho sản phẩm này. Bấm "Nạp Video Vào Kho" để bổ sung.</span>';
                return;
            }

            strip.innerHTML = videos.map((v, i) => {
                const fname = v.filename || `video_${i+1}.mp4`;
                const vUrl = v.stream_url || `/api/vault/video/${productId}/${fname}`;
                const tag = v.segment_tag ? `<span class="text-[7px] bg-emerald-500/20 text-emerald-300 px-1 rounded uppercase font-bold">${v.segment_tag}</span>` : '';
                return `
                    <div class="relative group flex-shrink-0 bg-dark-900 border border-dark-700 hover:border-emerald-400 rounded-lg p-1.5 flex flex-col gap-1 transition-all shadow-sm max-w-[130px]" title="${fname}">
                        <div class="flex items-center justify-between gap-1">
                            <span class="text-[9px] font-bold text-white truncate max-w-[80px]">${fname}</span>
                            ${tag}
                        </div>
                        <div class="flex items-center gap-1">
                            <button type="button" onclick="previewVaultVideoDirectly('${vUrl}', '${fname}')" class="text-[9px] px-1.5 py-0.5 bg-emerald-600/30 hover:bg-emerald-600/50 text-emerald-300 font-bold rounded flex items-center gap-0.5">
                                <i class="fa-solid fa-play text-[8px]"></i> Xem
                            </button>
                            <span class="text-[8px] text-slate-400 font-mono">${(v.size_bytes ? (v.size_bytes / (1024*1024)).toFixed(1) + 'MB' : '')}</span>
                        </div>
                    </div>
                `;
            }).join('');
        }
    } catch (e) {
        console.warn('[Studio] Failed to load vault videos:', e);
    }
}

function previewVaultVideoDirectly(videoUrl, filename) {
    const mainVideo = document.getElementById('studio-live-video');
    if (mainVideo) {
        mainVideo.src = videoUrl;
        mainVideo.classList.remove('hidden');
        mainVideo.play().catch(() => {});
        showToast(`▶️ Đang phát thử video kho: ${filename}`);
    }
}

async function autoMapVaultVideosToSegments() {
    const prodId = activeProductId || 'SKU_POLO_01';
    const btn = document.getElementById('btnAutoMapVideos');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>Đang phân bổ...</span>';
    }

    try {
        const res = await fetch(`/api/tiktok/products/vault/${prodId}/smart_videos`);
        if (res.ok) {
            const data = await res.json();
            const urls = data.video_urls || [];
            
            if (urls.length >= 4) {
                for (let i = 1; i <= 4; i++) {
                    const vUrl = urls[i - 1];
                    const vName = vUrl.split('/').pop() || `seg_${i}.mp4`;
                    uploadedVideos[i] = {
                        name: vName,
                        url: vUrl,
                        duration: (i === 2 ? 6.0 : (i === 3 ? 5.5 : 4.5)),
                        layout: 'FULL_SCREEN'
                    };

                    const statusEl = document.getElementById(`video-status-${i}`);
                    const cardEl = document.getElementById(`seg-card-${i}`);
                    if (statusEl) {
                        statusEl.innerText = `✓ Kho: ${vName}`;
                        statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
                    }
                    if (cardEl) {
                        cardEl.classList.remove('border-dark-800');
                        cardEl.classList.add('border-emerald-500/50');
                    }
                }

                // Store into multiProductStore
                if (multiProductStore[prodId]) {
                    multiProductStore[prodId].videos = { ...uploadedVideos };
                }

                previewSegment(1);
                showToast(`🧠 Đã tự động phân bổ 4 video kho vào 4 phân đoạn live!`);
            } else {
                showToast('Chưa đủ video trong kho để phân bổ tự động. Hãy tải thêm video.');
            }
        }
    } catch (e) {
        console.error('[Studio] Auto-map error:', e);
        showToast('❌ Lỗi khi phân bổ video tự động.');
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i> <span>🧠 Tự Động Phân Bổ 4 Đoạn</span>';
        }
    }
}

// =========================================================
// 🔊 STUDIO AUDIO ENGINE: VIDEO SOUND & SPEECH PREVIEW
// =========================================================

let isStudioVideoMuted = false;
let studioVideoVolumeLevel = 1.0;

function toggleStudioVideoAudio() {
    isStudioVideoMuted = !isStudioVideoMuted;
    const liveVideo = document.getElementById('studio-live-video');
    const pipVideo = document.getElementById('studio-pip-video');
    const icon = document.getElementById('iconStudioVideoAudio');
    const label = document.getElementById('labelStudioVideoAudio');
    const status = document.getElementById('studioAudioStatus');

    if (liveVideo) {
        liveVideo.muted = isStudioVideoMuted;
        liveVideo.volume = studioVideoVolumeLevel;
    }
    if (pipVideo) {
        pipVideo.muted = isStudioVideoMuted;
        pipVideo.volume = studioVideoVolumeLevel;
    }

    if (isStudioVideoMuted) {
        if (icon) icon.className = 'fa-solid fa-volume-xmark text-slate-400';
        if (label) label.innerText = 'Bật Tiếng Video';
        if (status) {
            status.innerText = 'Đã Tắt Tiếng';
            status.className = 'text-[10px] font-bold text-slate-400';
        }
    } else {
        if (icon) icon.className = 'fa-solid fa-volume-high text-emerald-400';
        if (label) label.innerText = 'Tắt Tiếng Video';
        if (status) {
            status.innerText = 'Đã Bật Âm Thanh';
            status.className = 'text-[10px] font-bold text-emerald-400';
        }
    }
}

function setStudioVideoVolume(val) {
    studioVideoVolumeLevel = Math.max(0, Math.min(1, parseInt(val, 10) / 100));
    const liveVideo = document.getElementById('studio-live-video');
    const pipVideo = document.getElementById('studio-pip-video');
    const volText = document.getElementById('studioVideoVolText');
    if (volText) volText.innerText = `${val}%`;

    if (liveVideo) {
        liveVideo.volume = studioVideoVolumeLevel;
        if (studioVideoVolumeLevel > 0) liveVideo.muted = false;
    }
    if (pipVideo) {
        pipVideo.volume = studioVideoVolumeLevel;
        if (studioVideoVolumeLevel > 0) pipVideo.muted = false;
    }
}

function speakCurrentSegment() {
    const subtitleEl = document.getElementById('previewSubtitleText');
    const text = subtitleEl ? subtitleEl.innerText.replace(/^"|"$/g, '').trim() : '';
    if (!text) return;

    if (typeof LiveSpeechEngine !== 'undefined' && typeof LiveSpeechEngine.speak === 'function') {
        LiveSpeechEngine.unlockAudioContext();
        LiveSpeechEngine.playTingTing();
        LiveSpeechEngine.speak(text, { interrupt: true });
        showStudioToast(`🎙️ Đang đọc thử phân đoạn: "${text.substring(0, 30)}..."`);
    } else {
        showStudioToast('⚠️ Bộ tạo giọng nói chưa sẵn sàng.');
    }
}

// =========================================================================
// 🎛️ 3-LAYER VISUAL & BACKGROUND AUDIO (BGM) CONFIGURATION ENGINE
// =========================================================================

let customStudioConfig = {
    layer1: {
        globalLayout: 'FULL_SCREEN' // FULL_SCREEN | PIP_CORNER | AUTO_LOOP
    },
    layer2: {
        shopName: 'SCMD FASHION STORE',
        slogan: 'Chuyên Thời Trang Cao Cấp',
        categoryTag: '🔥 TOP 1 XU HƯỚNG',
        cardMode: 'DORMANT', // DORMANT | HIGHLIGHT | URGENCY
        stock: 50
    },
    layer3: {
        enabled: true,
        position: 'MID_RIGHT', // MID_RIGHT | MID_LEFT | MID_CENTER
        voiceId: 'vi-VN-HoaiMyNeural'
    },
    audio_bgm: {
        track: 'trendy_vibrant', // trendy_vibrant | acoustic_relax | edm_sale | lofi_chill | none
        volume: 30,
        enabled: true
    }
};

// Web Audio Ambient Synthesizer for Preview
let bgmAudioCtx = null;
let bgmGainNode = null;
let isBgmPlaying = false;
let bgmIntervalId = null;

function setCardDisplayMode(mode) {
    customStudioConfig.layer2.cardMode = mode;
    const btnDormant = document.getElementById('btnCardModeDormant');
    const btnHighlight = document.getElementById('btnCardModeHighlight');
    const btnUrgency = document.getElementById('btnCardModeUrgency');
    const badge = document.getElementById('currentCardModeBadge');

    const activeClass = 'py-1.5 px-2 rounded-xl border border-sky-500/60 bg-sky-950/60 text-sky-200 text-center transition-all text-[11px] font-bold shadow-sm';
    const inactiveClass = 'py-1.5 px-2 rounded-xl border border-dark-700 bg-dark-950 text-slate-400 text-center hover:border-slate-600 transition-all text-[11px] font-bold';

    if (btnDormant) btnDormant.className = (mode === 'DORMANT') ? activeClass : inactiveClass;
    if (btnHighlight) btnHighlight.className = (mode === 'HIGHLIGHT') ? activeClass : inactiveClass;
    if (btnUrgency) btnUrgency.className = (mode === 'URGENCY') ? 'py-1.5 px-2 rounded-xl border border-red-500/60 bg-red-950/60 text-red-200 text-center transition-all text-[11px] font-bold shadow-sm' : inactiveClass;

    if (badge) {
        if (mode === 'DORMANT') { badge.innerText = 'Mini Thu Gọn'; badge.className = 'text-[9px] text-sky-400 font-mono font-bold'; }
        else if (mode === 'HIGHLIGHT') { badge.innerText = 'Mở Rộng Chi Tiết'; badge.className = 'text-[9px] text-emerald-400 font-mono font-bold'; }
        else if (mode === 'URGENCY') { badge.innerText = 'Flash Sale Khẩn Cấp'; badge.className = 'text-[9px] text-red-400 font-mono font-bold'; }
    }

    updateWYSIWYGPreview();
    saveStudioCustomConfig();
}

function setGlobalVideoLayout(layout) {
    customStudioConfig.layer1.globalLayout = layout;
    const btnFull = document.getElementById('btnVideoLayoutFull');
    const btnPip = document.getElementById('btnVideoLayoutPip');
    const btnAuto = document.getElementById('btnVideoLayoutAuto');
    const badge = document.getElementById('videoLayoutBadge');

    const activeClass = 'px-2.5 py-1 rounded-lg bg-sky-500/20 border border-sky-500/50 text-sky-300 text-[11px] font-bold transition shadow-sm';
    const inactiveClass = 'px-2.5 py-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 text-[11px] font-bold transition';

    if (btnFull) btnFull.className = (layout === 'FULL_SCREEN') ? activeClass : inactiveClass;
    if (btnPip) btnPip.className = (layout === 'PIP_CORNER') ? activeClass : inactiveClass;
    if (btnAuto) btnAuto.className = (layout === 'AUTO_LOOP') ? activeClass : inactiveClass;

    if (badge) {
        if (layout === 'FULL_SCREEN') badge.innerText = 'Toàn Màn Hình';
        else if (layout === 'PIP_CORNER') badge.innerText = 'PIP Góc Phải';
        else badge.innerText = 'Tự Xoay Vòng';
    }

    // Propagate layout to segment selectors if full or pip
    for (let i = 1; i <= 4; i++) {
        const sel = document.getElementById(`layout-select-${i}`);
        if (sel) {
            if (layout === 'FULL_SCREEN') sel.value = 'FULL_SCREEN';
            else if (layout === 'PIP_CORNER') sel.value = 'PIP_CORNER';
        }
    }

    updateWYSIWYGPreview();
    saveStudioCustomConfig();
}

function toggleMCOnOff() {
    customStudioConfig.layer3.enabled = !customStudioConfig.layer3.enabled;
    const btn = document.getElementById('btnToggleMCOnOff');
    const wrapper = document.getElementById('studio-mc-wrapper');

    if (customStudioConfig.layer3.enabled) {
        if (btn) {
            btn.className = 'px-2 py-0.5 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 text-[10px] font-bold transition';
            btn.innerText = '✓ Đang Bật MC';
        }
        if (wrapper) wrapper.style.display = 'flex';
    } else {
        if (btn) {
            btn.className = 'px-2 py-0.5 rounded-lg bg-red-500/20 border border-red-500/40 text-red-300 text-[10px] font-bold transition';
            btn.innerText = '✕ Đã Tắt MC';
        }
        if (wrapper) wrapper.style.display = 'none';
    }

    saveStudioCustomConfig();
}

function setMCPositionMode(pos) {
    customStudioConfig.layer3.position = pos;
    const btnRoam = document.getElementById('btnMCPosRoam');
    const btnRight = document.getElementById('btnMCPosRight');
    const btnLeft = document.getElementById('btnMCPosLeft');
    const btnCenter = document.getElementById('btnMCPosCenter');
    const wrapper = document.getElementById('studio-mc-wrapper');

    const activeClass = 'py-1 px-1 rounded-lg bg-emerald-600/40 border border-emerald-500 text-emerald-200 transition font-bold text-[9px] text-center truncate';
    const inactiveClass = 'py-1 px-1 rounded-lg bg-dark-800 border border-dark-700 text-slate-400 hover:text-slate-200 transition font-bold text-[9px] text-center truncate';

    if (btnRoam) btnRoam.className = (pos === 'AUTO_ROAM') ? activeClass : inactiveClass;
    if (btnRight) btnRight.className = (pos === 'MID_RIGHT') ? activeClass : inactiveClass;
    if (btnLeft) btnLeft.className = (pos === 'MID_LEFT') ? activeClass : inactiveClass;
    if (btnCenter) btnCenter.className = (pos === 'MID_CENTER') ? activeClass : inactiveClass;

    if (typeof window !== 'undefined' && typeof window.setMCRoamMode === 'function') {
        window.setMCRoamMode(pos === 'AUTO_ROAM');
    }

    if (wrapper) {
        wrapper.style.top = '40%';
        wrapper.style.bottom = 'auto';
        wrapper.style.width = '28%';
        wrapper.style.aspectRatio = '7/10';

        if (pos === 'AUTO_ROAM') {
            wrapper.style.right = '4%';
            wrapper.style.left = 'auto';
            wrapper.className = 'layer-mascot pos-bottom-right absolute z-25 pointer-events-none flex items-center justify-center transition-all duration-500';
            showToast('✨ Mascot kích hoạt chế độ Bay Lượn Tự Do & Nhào Lộn 3D');
        } else if (pos === 'MID_RIGHT') {
            wrapper.style.right = '4%';
            wrapper.style.left = 'auto';
            wrapper.className = 'layer-mascot pos-bottom-right absolute z-25 pointer-events-none flex items-center justify-center transition-all duration-300';
        } else if (pos === 'MID_LEFT') {
            wrapper.style.left = '4%';
            wrapper.style.right = 'auto';
            wrapper.className = 'layer-mascot pos-bottom-left absolute z-25 pointer-events-none flex items-center justify-center transition-all duration-300';
        } else if (pos === 'MID_CENTER') {
            wrapper.style.left = '36%';
            wrapper.style.right = 'auto';
            wrapper.className = 'layer-mascot pos-center absolute z-25 pointer-events-none flex items-center justify-center transition-all duration-300';
        }
    }

    saveStudioCustomConfig();
}

function triggerStudioMCSpin() {
    if (typeof window !== 'undefined' && typeof window.triggerMCSpin === 'function') {
        window.triggerMCSpin();
        showToast('🌀 Mascot biểu diễn Nhào Lộn 360° & Phun Sao!');
    }
}

function triggerStudioVictoryCelebration(buyerName = 'Khách VIP') {
    const buyers = ['Anh Nam (Hà Nội)', 'Chị Linh (TP.HCM)', 'Anh Tuấn (Đà Nẵng)', 'Chị Mai (Cần Thơ)', 'Khách VIP Live'];
    const selectedBuyer = buyerName === 'Khách VIP' ? buyers[Math.floor(Math.random() * buyers.length)] : buyerName;
    if (typeof window !== 'undefined' && typeof window.triggerVictoryCelebration === 'function') {
        window.triggerVictoryCelebration(selectedBuyer);
    }
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.playTingTing();
        LiveSpeechEngine.playOrderCelebration();
    }
    showToast(`🏆 Kích hoạt Bay Xoáy Ốc & Vinh Danh Khách Hàng: ${selectedBuyer}!`);
}

function changeAiVoice(voiceId) {
    customStudioConfig.layer3.voiceId = voiceId;
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.setVoice(voiceId);
    }
    saveStudioCustomConfig();
    try {
        fetch('/api/tts/voice', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ voice_id: voiceId })
        }).catch(() => {});
    } catch(e) {}
}

function testPlayAiVoice() {
    const sel = document.getElementById('aiVoiceSelect');
    const voiceId = sel ? sel.value : (customStudioConfig.layer3?.voiceId || 'vi-VN-HoaiMyNeural');
    const sampleTexts = [
        "Dạ em chào anh chị! Hôm nay shop em lên rất nhiều deal giảm giá sốc, mời anh chị bấm vào giỏ hàng góc trái màn hình để săn ngay nhé ạ!",
        "Áo chất liệu cotton cá sấu cao cấp, co giãn bốn chiều không nhăn xù lông, bảo hành đổi trả miễn phí tận nhà ạ!",
        "Dạ shop em cảm ơn quý khách đã tin tưởng và ủng hộ đặt đơn hàng thành công ạ!"
    ];
    const text = sampleTexts[Math.floor(Math.random() * sampleTexts.length)];
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.speak(text, { voice: voiceId, interrupt: true });
        showToast(`🎙️ Đang phát thử giọng: ${voiceId}`);
    }
}

function changeBgmTrack(track) {
    customStudioConfig.audio_bgm.track = track;
    const statusText = document.getElementById('bgmStatusText');
    if (statusText) {
        if (track === 'none') {
            statusText.innerText = 'Đã Tắt Nhạc Nền';
            statusText.className = 'text-[10px] font-bold text-slate-400';
        } else {
            statusText.innerText = 'BGM Đang Sẵn Sàng';
            statusText.className = 'text-[10px] font-bold text-emerald-400';
        }
    }

    if (isBgmPlaying) {
        startSynthesizedBGM(track, customStudioConfig.audio_bgm.volume);
    }
    saveStudioCustomConfig();
}

function setBgmVolume(val) {
    const vol = parseInt(val, 10);
    customStudioConfig.audio_bgm.volume = vol;
    const txt = document.getElementById('bgmVolText');
    if (txt) txt.innerText = `${vol}%`;

    if (bgmGainNode && bgmAudioCtx) {
        bgmGainNode.gain.setValueAtTime(Math.max(0, Math.min(1, vol / 100)) * 0.15, bgmAudioCtx.currentTime);
    }
    saveStudioCustomConfig();
}

function startSynthesizedBGM(trackType, volumeLevel) {
    stopSynthesizedBGM();
    if (trackType === 'none') return;

    try {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        bgmAudioCtx = new AudioContext();
        bgmGainNode = bgmAudioCtx.createGain();
        bgmGainNode.gain.setValueAtTime(Math.max(0, Math.min(1, volumeLevel / 100)) * 0.15, bgmAudioCtx.currentTime);
        bgmGainNode.connect(bgmAudioCtx.destination);

        const chordProgressions = {
            trendy_vibrant: [
                [261.63, 329.63, 392.00, 523.25], // C
                [349.23, 440.00, 523.25, 659.25], // F
                [392.00, 493.88, 587.33, 783.99], // G
                [220.00, 261.63, 329.63, 440.00]  // Am
            ],
            acoustic_relax: [
                [220.00, 261.63, 329.63, 392.00], // Am7
                [174.61, 220.00, 261.63, 329.63], // Fmaj7
                [261.63, 329.63, 392.00, 493.88], // Cmaj7
                [196.00, 246.94, 293.66, 349.23]  // G7
            ],
            edm_sale: [
                [130.81, 196.00, 261.63, 311.13], // Cm
                [116.54, 174.61, 233.08, 293.66], // Bb
                [103.83, 155.56, 207.65, 261.63], // Ab
                [116.54, 174.61, 233.08, 293.66]  // Bb
            ],
            lofi_chill: [
                [261.63, 311.13, 392.00, 466.16], // Ebmaj7
                [233.08, 293.66, 349.23, 440.00], // Dm7
                [220.00, 261.63, 329.63, 392.00], // Cm7
                [196.00, 246.94, 293.66, 349.23]  // Bbmaj7
            ]
        };

        const chords = chordProgressions[trackType] || chordProgressions.trendy_vibrant;
        let chordIdx = 0;

        function playChord(chordNotes) {
            if (!bgmAudioCtx || bgmAudioCtx.state === 'closed') return;
            const now = bgmAudioCtx.currentTime;
            
            chordNotes.forEach(freq => {
                const osc = bgmAudioCtx.createOscillator();
                const oscGain = bgmAudioCtx.createGain();
                osc.type = trackType === 'edm_sale' ? 'sawtooth' : 'sine';
                osc.frequency.setValueAtTime(freq, now);

                oscGain.gain.setValueAtTime(0.001, now);
                oscGain.gain.linearRampToValueAtTime(0.08, now + 0.1);
                oscGain.gain.exponentialRampToValueAtTime(0.001, now + 1.8);

                osc.connect(oscGain);
                oscGain.connect(bgmGainNode);
                osc.start(now);
                osc.stop(now + 1.9);
            });
        }

        playChord(chords[0]);
        bgmIntervalId = setInterval(() => {
            chordIdx = (chordIdx + 1) % chords.length;
            playChord(chords[chordIdx]);
        }, 2000);

        isBgmPlaying = true;
    } catch(e) {
        console.warn('[Studio BGM] Web Audio init warning:', e);
    }
}

function stopSynthesizedBGM() {
    if (bgmIntervalId) {
        clearInterval(bgmIntervalId);
        bgmIntervalId = null;
    }
    if (bgmAudioCtx) {
        try { bgmAudioCtx.close(); } catch(e) {}
        bgmAudioCtx = null;
    }
    isBgmPlaying = false;
}

function toggleBgmTest() {
    const btn = document.getElementById('btnBgmTest');
    const icon = document.getElementById('iconBgmTest');
    const label = document.getElementById('labelBgmTest');

    if (isBgmPlaying) {
        stopSynthesizedBGM();
        if (icon) icon.className = 'fa-solid fa-play';
        if (label) label.innerText = 'Nghe Thử BGM';
        if (btn) btn.className = 'py-1.5 px-2 bg-pink-950/60 hover:bg-pink-900/80 border border-pink-800/40 text-pink-300 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition';
    } else {
        const track = customStudioConfig.audio_bgm.track || 'trendy_vibrant';
        if (track === 'none') {
            showStudioToast('⚠️ Nhạc nền đang ở chế độ Tắt. Hãy chọn 1 bài nhạc.');
            return;
        }
        startSynthesizedBGM(track, customStudioConfig.audio_bgm.volume);
        if (icon) icon.className = 'fa-solid fa-stop';
        if (label) label.innerText = 'Dừng BGM';
        if (btn) btn.className = 'py-1.5 px-2 bg-pink-600/40 border border-pink-500 text-pink-100 rounded-xl text-[11px] font-bold flex items-center justify-center gap-1.5 transition shadow';
    }
}

function updateWYSIWYGPreview() {
    // 1. Shop Name & Slogan & Category Tag
    const shopNameInput = document.getElementById('aiShopName');
    const sloganInput = document.getElementById('aiShopSlogan');
    const tagSelect = document.getElementById('aiCategoryTag');

    const shopBadge = document.getElementById('previewShopBadge');
    const catBadge = document.getElementById('previewCategoryBadge');

    if (shopNameInput && shopBadge) shopBadge.innerText = shopNameInput.value || 'SCMD STORE';
    if (tagSelect && catBadge) catBadge.innerText = tagSelect.value || '🔥 TOP 1 XU HƯỚNG';

    // 2. Product Name, Price, Discount, Stock
    const pNameInput = document.getElementById('aiProdName');
    const pPriceInput = document.getElementById('aiProdPrice');
    const pDiscountInput = document.getElementById('aiProdDiscount');
    const pStockInput = document.getElementById('aiProdStock');

    const miniTitle = document.getElementById('previewProdMiniTitle');
    const miniPrice = document.getElementById('previewProdMiniPrice');
    const miniBasePrice = document.getElementById('previewProdMiniBasePrice');
    const stockBadge = document.getElementById('previewProdStockBadge');
    const cardContainer = document.getElementById('previewProdCardContainer');

    const basePrice = parseInt(pPriceInput?.value || 399000, 10);
    const discountPct = parseInt(pDiscountInput?.value || 35, 10);
    const livePrice = Math.round(basePrice * (100 - discountPct) / 100);
    const stock = parseInt(pStockInput?.value || 50, 10);

    if (miniTitle && pNameInput) miniTitle.innerText = pNameInput.value;
    if (miniPrice) miniPrice.innerText = `${livePrice.toLocaleString('vi-VN')}đ`;
    if (miniBasePrice) miniBasePrice.innerText = `${basePrice.toLocaleString('vi-VN')}đ`;
    if (stockBadge) stockBadge.innerText = `⚡ CÒN ${stock} CHIẾC`;

    // 3. Card Container State Styling
    if (cardContainer) {
        const mode = customStudioConfig.layer2.cardMode || 'DORMANT';
        if (mode === 'URGENCY') {
            cardContainer.className = 'absolute top-9 right-2.5 z-40 bg-dark-950/95 border-2 border-red-500 rounded-xl p-1.5 flex items-center gap-2 shadow-2xl backdrop-blur-md max-w-[170px] transition-all animate-pulse';
        } else if (mode === 'HIGHLIGHT') {
            cardContainer.className = 'absolute top-9 right-2.5 z-40 bg-dark-950/95 border-2 border-sky-400 rounded-xl p-1.5 flex items-center gap-2 shadow-2xl backdrop-blur-md max-w-[170px] transition-all';
        } else {
            cardContainer.className = 'absolute top-9 right-2.5 z-40 bg-dark-950/95 border border-sky-500/50 rounded-xl p-1.5 flex items-center gap-2 shadow-xl backdrop-blur-md max-w-[170px] transition-all';
        }
    }

    // 4. Update customStudioConfig
    if (shopNameInput) customStudioConfig.layer2.shopName = shopNameInput.value;
    if (sloganInput) customStudioConfig.layer2.slogan = sloganInput.value;
    if (tagSelect) customStudioConfig.layer2.categoryTag = tagSelect.value;
    if (pStockInput) customStudioConfig.layer2.stock = stock;
}

function saveStudioCustomConfig() {
    try {
        localStorage.setItem('scmd_studio_custom_config', JSON.stringify(customStudioConfig));
        fetch('/api/studio/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(customStudioConfig)
        }).catch(() => {});
    } catch(e) {}
}

async function applyAllToLive() {
    // 1. Refresh latest WYSIWYG form inputs into customStudioConfig
    updateWYSIWYGPreview();
    saveStudioCustomConfig();

    // 2. POST to /api/studio/config
    let apiSuccess = false;
    try {
        const res = await fetch('/api/studio/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(customStudioConfig)
        });
        if (res.ok) {
            apiSuccess = true;
            const data = await res.json();
            console.log('[Studio] Synchronized studio config to server:', data);
        }
    } catch(e) {
        console.warn('[Studio] Failed to sync studio config to server:', e);
    }

    // 3. Multi-Product Timeline & Video Package Sync
    if (typeof syncAllProductsToLive === 'function') {
        try {
            await syncAllProductsToLive();
        } catch(e) {}
    }

    showStudioToast('🚀 Đã lưu và đồng bộ 3 Lớp Thị Giác & Âm Thanh sang phòng Live thành công!');
}

function loadStudioCustomConfig() {
    try {
        const raw = localStorage.getItem('scmd_studio_custom_config');
        if (raw) {
            const saved = JSON.parse(raw);
            if (saved.layer1) customStudioConfig.layer1 = Object.assign(customStudioConfig.layer1, saved.layer1);
            if (saved.layer2) customStudioConfig.layer2 = Object.assign(customStudioConfig.layer2, saved.layer2);
            if (saved.layer3) customStudioConfig.layer3 = Object.assign(customStudioConfig.layer3, saved.layer3);
            if (saved.audio_bgm) customStudioConfig.audio_bgm = Object.assign(customStudioConfig.audio_bgm, saved.audio_bgm);

            // Populate form values
            const shopNameInput = document.getElementById('aiShopName');
            const sloganInput = document.getElementById('aiShopSlogan');
            const tagSelect = document.getElementById('aiCategoryTag');
            const stockInput = document.getElementById('aiProdStock');
            const voiceSelect = document.getElementById('aiVoiceSelect');
            const bgmSelect = document.getElementById('bgmTrackSelect');
            const bgmSlider = document.getElementById('bgmVolumeSlider');

            if (shopNameInput && customStudioConfig.layer2.shopName) shopNameInput.value = customStudioConfig.layer2.shopName;
            if (sloganInput && customStudioConfig.layer2.slogan) sloganInput.value = customStudioConfig.layer2.slogan;
            if (tagSelect && customStudioConfig.layer2.categoryTag) tagSelect.value = customStudioConfig.layer2.categoryTag;
            if (stockInput && customStudioConfig.layer2.stock) stockInput.value = customStudioConfig.layer2.stock;
            if (voiceSelect && customStudioConfig.layer3.voiceId) voiceSelect.value = customStudioConfig.layer3.voiceId;
            if (bgmSelect && customStudioConfig.audio_bgm.track) bgmSelect.value = customStudioConfig.audio_bgm.track;
            if (bgmSlider && customStudioConfig.audio_bgm.volume !== undefined) {
                bgmSlider.value = customStudioConfig.audio_bgm.volume;
                const txt = document.getElementById('bgmVolText');
                if (txt) txt.innerText = `${customStudioConfig.audio_bgm.volume}%`;
            }

            if (customStudioConfig.layer2.cardMode) setCardDisplayMode(customStudioConfig.layer2.cardMode);
            if (customStudioConfig.layer3.position) setMCPositionMode(customStudioConfig.layer3.position);
            if (customStudioConfig.layer1.globalLayout) setGlobalVideoLayout(customStudioConfig.layer1.globalLayout);
            updateWYSIWYGPreview();
        }
    } catch(e) {}
}

// Also load from server config if available
async function fetchServerStudioConfig() {
    try {
        const res = await fetch('/api/studio/config');
        if (res.ok) {
            const data = await res.json();
            if (data && data.studio_config) {
                const sc = data.studio_config;
                if (sc.shop_name) customStudioConfig.layer2.shopName = sc.shop_name;
                if (sc.shop_slogan) customStudioConfig.layer2.slogan = sc.shop_slogan;
                if (sc.category_tag) customStudioConfig.layer2.categoryTag = sc.category_tag;
                if (sc.card_display_mode) customStudioConfig.layer2.cardMode = sc.card_display_mode;
                if (sc.layer1_global_layout) customStudioConfig.layer1.globalLayout = sc.layer1_global_layout;
                if (sc.layer3_mc_enabled !== undefined) customStudioConfig.layer3.enabled = sc.layer3_mc_enabled;
                if (sc.layer3_mc_position) customStudioConfig.layer3.position = sc.layer3_mc_position;
                if (sc.layer3_ai_voice) customStudioConfig.layer3.voiceId = sc.layer3_ai_voice;
                if (sc.audio_bgm_track) customStudioConfig.audio_bgm.track = sc.audio_bgm_track;
                if (sc.audio_bgm_volume !== undefined) customStudioConfig.audio_bgm.volume = sc.audio_bgm_volume;
                loadStudioCustomConfig();
            }
        }
    } catch(e) {}
}

// Toast Notification Helpers
let studioToastTimeout = null;
function showStudioToast(msg) {
    const toast = document.getElementById('studioToast');
    const toastMsg = document.getElementById('toastMsg');
    if (!toast || !toastMsg) return;

    toastMsg.innerText = msg;
    toast.classList.remove('opacity-0', 'pointer-events-none');
    toast.classList.add('opacity-100');

    if (studioToastTimeout) clearTimeout(studioToastTimeout);
    studioToastTimeout = setTimeout(() => {
        toast.classList.remove('opacity-100');
        toast.classList.add('opacity-0', 'pointer-events-none');
    }, 3500);
}

function showToast(msg) {
    showStudioToast(msg);
}

// Hook into DOMContentLoaded
window.addEventListener('DOMContentLoaded', () => {
    loadStudioCustomConfig();
    fetchServerStudioConfig();
});



```


======================================================================
### FILE: `ui/style.css` (377 lines)
======================================================================

```css
:root {
    --bg-main: #0B0F19;
    --bg-card: #131B2E;
    --bg-card-hover: #1A243D;
    --border-color: #1F2E4D;
    --text-main: #F1F5F9;
    --text-muted: #94A3B8;
    --primary: #3B82F6;
    --primary-hover: #2563EB;
    --danger: #EF4444;
    --danger-hover: #DC2626;
    --warning: #F59E0B;
    --warning-hover: #D97706;
    --success: #10B981;
    --accent: #8B5CF6;
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

body {
    background-color: var(--bg-main);
    color: var(--text-main);
    min-height: 100vh;
    padding: 20px;
}

.app-container {
    max-width: 1440px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 20px;
}

/* Header */
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    padding: 16px 24px;
    border-radius: 12px;
}

.header-left {
    display: flex;
    align-items: center;
    gap: 16px;
}

.logo-badge {
    background: linear-gradient(135deg, #3B82F6, #8B5CF6);
    color: #FFF;
    font-weight: 800;
    font-size: 14px;
    padding: 6px 12px;
    border-radius: 8px;
    letter-spacing: 1px;
}

.header-title h1 {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-main);
}

.version-tag {
    font-size: 12px;
    color: var(--text-muted);
}

.header-center {
    display: flex;
    align-items: center;
    gap: 16px;
}

.status-indicator {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #064E3B;
    padding: 6px 14px;
    border-radius: 20px;
}

.status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
}

.status-text {
    font-size: 13px;
    font-weight: 700;
    color: #6EE7B7;
}

.mode-badge {
    background: #1E293B;
    border: 1px solid #334155;
    color: #93C5FD;
    font-weight: 600;
    font-size: 13px;
    padding: 6px 14px;
    border-radius: 20px;
}

/* Sections */
.section-card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 20px;
}

.section-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border-color);
}

.section-header h2 {
    font-size: 16px;
    font-weight: 700;
    color: #E2E8F0;
}

.section-header .caption {
    font-size: 12px;
    color: var(--text-muted);
}

/* 4 Layers Grid */
.layers-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
}

.layer-card {
    background: #0F172A;
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.layer-badge {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
    color: #38BDF8;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.overlay-link {
    color: #93C5FD;
    text-decoration: none;
    background: rgba(59, 130, 246, 0.2);
    border: 1px solid rgba(59, 130, 246, 0.4);
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 600;
    transition: all 0.15s ease;
}

.overlay-link:hover {
    background: #3B82F6;
    color: #FFF;
}

.mc-avatar-display {
    display: flex;
    gap: 12px;
    align-items: center;
}

.mc-canvas-wrapper {
    width: 110px;
    height: 140px;
    background: radial-gradient(circle at center, #1E293B 0%, #0F172A 100%);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    justify-content: center;
    align-items: center;
}

#dashboard-mc-canvas {
    width: 100%;
    height: 100%;
}

.audio-state-display {
    display: flex;
    gap: 12px;
    align-items: center;
}

.avatar-icon {
    font-size: 32px;
}

.mc-info, .audio-info {
    font-size: 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.info-row span {
    color: var(--text-muted);
}

.connected-badge {
    color: #34D399;
    font-weight: 600;
}

.live-event-stream {
    height: 120px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 12px;
}

.stream-item {
    background: #1E293B;
    padding: 6px 8px;
    border-radius: 4px;
}

.stream-item.order { border-left: 3px solid #F59E0B; }
.stream-item.gift { border-left: 3px solid #EC4899; }
.stream-item.comment { border-left: 3px solid #3B82F6; }

/* Bottom Grid */
.bottom-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}

.active-owners-box, .resume-queue-box {
    margin-bottom: 16px;
}

.active-owners-box h3, .resume-queue-box h3 {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 8px;
}

.owners-list {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.owner-pill {
    background: #1E3A8A;
    border: 1px solid #3B82F6;
    color: #93C5FD;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}

.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
}

.data-table th {
    background: #0F172A;
    color: var(--text-muted);
    text-align: left;
    padding: 8px;
    border-bottom: 1px solid var(--border-color);
}

.data-table td {
    padding: 8px;
    border-bottom: 1px solid #1E293B;
}

.empty-cell {
    text-align: center;
    color: #64748B;
    padding: 16px !important;
}

/* Controls */
.control-group {
    margin-bottom: 16px;
}

.control-group label {
    display: block;
    font-size: 13px;
    font-weight: 600;
    color: #CBD5E1;
    margin-bottom: 8px;
}

.input-inline {
    display: flex;
    gap: 8px;
}

select {
    flex: 1;
    background: #0F172A;
    border: 1px solid var(--border-color);
    color: #FFF;
    padding: 8px 12px;
    border-radius: 6px;
    font-size: 13px;
}

.button-group {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.btn {
    border: none;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
}

.btn-primary { background: var(--primary); color: #FFF; }
.btn-primary:hover { background: var(--primary-hover); }

.btn-danger { background: var(--danger); color: #FFF; }
.btn-danger:hover { background: var(--danger-hover); }

.btn-warning { background: var(--warning); color: #1E293B; }
.btn-warning:hover { background: var(--warning-hover); }

.btn-outline {
    background: transparent;
    border: 1px solid var(--border-color);
    color: #94A3B8;
}
.btn-outline:hover {
    background: #1E293B;
    color: #FFF;
    border-color: #475569;
}

```


======================================================================
### FILE: `ui/test_speech.mp3` (0 lines)
======================================================================

```

```


======================================================================
### FILE: `ui/video_store.js` (82 lines)
======================================================================

```javascript
/**
 * VideoStore (IndexedDB): Cross-page binary video persistence.
 * Allows studio.html, index.html, and mc-overlay.html to share
 * full HD / 4K video files without losing them on navigation or reload.
 */

const DB_NAME = 'SCMD_VideoDB';
const DB_VERSION = 1;
const STORE_NAME = 'videos';

function openVideoDB() {
    return new Promise((resolve, reject) => {
        const req = indexedDB.open(DB_NAME, DB_VERSION);
        req.onupgradeneeded = (e) => {
            const db = e.target.result;
            if (!db.objectStoreNames.contains(STORE_NAME)) {
                db.createObjectStore(STORE_NAME);
            }
        };
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => reject(req.error);
    });
}

async function saveVideoBlob(key, blob, meta = {}) {
    try {
        const db = await openVideoDB();
        return new Promise((resolve, reject) => {
            const tx = db.transaction(STORE_NAME, 'readwrite');
            const store = tx.objectStore(STORE_NAME);
            const data = { blob, meta, timestamp: Date.now() };
            const req = store.put(data, key);
            req.onsuccess = () => resolve(true);
            req.onerror = () => reject(req.error);
        });
    } catch (e) {
        console.error('Failed to save video blob to IndexedDB:', e);
        return false;
    }
}

async function getVideoBlob(key) {
    try {
        const db = await openVideoDB();
        return new Promise((resolve, reject) => {
            const tx = db.transaction(STORE_NAME, 'readonly');
            const store = tx.objectStore(STORE_NAME);
            const req = store.get(key);
            req.onsuccess = () => resolve(req.result || null);
            req.onerror = () => reject(req.error);
        });
    } catch (e) {
        console.error('Failed to get video blob from IndexedDB:', e);
        return null;
    }
}

async function getAllVideos() {
    try {
        const db = await openVideoDB();
        return new Promise((resolve, reject) => {
            const tx = db.transaction(STORE_NAME, 'readonly');
            const store = tx.objectStore(STORE_NAME);
            const req = store.getAll();
            const keysReq = store.getAllKeys();
            
            tx.oncomplete = () => {
                const results = {};
                const keys = keysReq.result || [];
                const values = req.result || [];
                keys.forEach((k, i) => {
                    results[k] = values[i];
                });
                resolve(results);
            };
            tx.onerror = () => reject(tx.error);
        });
    } catch (e) {
        console.error('Failed to get all videos:', e);
        return {};
    }
}

```
