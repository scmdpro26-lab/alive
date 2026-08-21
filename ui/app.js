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



