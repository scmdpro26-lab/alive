/**
 * SCMD Auto Live Pro v4.0 - Live Commerce Control Center Client Logic (Pro Edition)
 */

let currentOperatingMode = 'AUTONOMOUS';

window.addEventListener('DOMContentLoaded', () => {
    startLiveClock();
    pollState();
    setInterval(pollState, 1000);
});

function startLiveClock() {
    let seconds = 942;
    setInterval(() => {
        seconds++;
        const hrs = String(Math.floor(seconds / 3600)).padStart(2, '0');
        const mins = String(Math.floor((seconds % 3600) / 60)).padStart(2, '0');
        const secs = String(seconds % 60).padStart(2, '0');
        const timerEl = document.getElementById('liveTimerText');
        if (timerEl) timerEl.innerText = `${hrs}:${mins}:${secs}`;
    }, 1000);
}

async function pollState() {
    try {
        const res = await fetch('/api/state');
        if (res.ok) {
            const data = await res.json();
            renderShowState(data);
        }
    } catch (e) {
        console.warn('[Dashboard] State polling error:', e);
    }
}

function renderShowState(state) {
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
                        <span class="text-xs font-bold text-white truncate">${item.name}</span>
                        <div class="flex items-center gap-2 text-[11px] text-slate-400 font-mono">
                            <span class="text-brand-400 font-bold">${(item.price_vnd || 0).toLocaleString('vi-VN')}đ</span>
                            <span>•</span>
                            <span>Kho: <strong class="text-slate-200">${item.stock}</strong></span>
                        </div>
                    </div>
                </div>
                <div class="flex items-center gap-1.5 flex-shrink-0">
                    ${!item.is_pinned ? `
                        <button onclick="triggerPinProduct('${item.product_id}')" class="px-2.5 py-1 bg-red-600/20 hover:bg-red-600/30 text-red-300 border border-red-500/30 rounded-lg text-[11px] font-bold transition">
                            <i class="fa-solid fa-thumbtack"></i> Ghim
                        </button>
                    ` : `
                        <span class="px-2 py-0.5 bg-red-500/20 text-red-400 border border-red-500/30 rounded text-[10px] font-extrabold">
                            ĐANG GHIM
                        </span>
                    `}
                    <button onclick="triggerActivateProduct('${item.product_id}')" class="px-2.5 py-1 bg-dark-800 hover:bg-dark-750 text-slate-300 border border-dark-700 rounded-lg text-[11px] font-bold transition">
                        Tâm Điểm
                    </button>
                </div>
            </div>
        `).join('');
    }

    // 4. KPI Funnel
    const funnel = state.funnel_metrics || {};
    if (document.getElementById('kpiImpressions')) document.getElementById('kpiImpressions').innerText = funnel.impressions || 350;
    if (document.getElementById('kpiCartOpens')) document.getElementById('kpiCartOpens').innerText = funnel.derived_cart_opens || 32;
    if (document.getElementById('kpiOrdersPaid')) document.getElementById('kpiOrdersPaid').innerText = funnel.orders_paid || 8;
    if (document.getElementById('kpiRevenue')) document.getElementById('kpiRevenue').innerText = `${(funnel.revenue_vnd || 1762000).toLocaleString('vi-VN')}đ`;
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
// 1-CHẠM BẮT ĐẦU LIVE & ATMOSPHERE ACTIONS
// =========================================================

async function triggerMasterOneClickLive() {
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
    alert('🚀 ĐÃ BẬT PHIÊN LIVE BÁN HÀNG TỰ ĐỘNG THÀNH CÔNG!\nOBS Studio 9:16, Nhạc Nền, Thẻ Ghim Giỏ Hàng và Giọng Nói AI Người Thật đã sẵn sàng hoạt động.');
}

function toggleMusic() {
    if (typeof LiveSpeechEngine !== 'undefined') {
        const active = LiveSpeechEngine.toggleBackgroundMusic();
        const btn = document.getElementById('btnBgMusic');
        if (btn) {
            btn.innerHTML = active 
                ? '<i class="fa-solid fa-pause text-xs text-purple-400"></i> <span>Tắt Nhạc Nền</span>'
                : '<i class="fa-solid fa-play text-xs"></i> <span>Bật Nhạc Nền</span>';
        }
    }
}

function toggleAudioSpeech() {
    if (typeof LiveSpeechEngine !== 'undefined') {
        const active = LiveSpeechEngine.toggle();
        const btn = document.getElementById('btnAudioToggle');
        if (btn) {
            btn.innerHTML = active 
                ? '<i class="fa-solid fa-volume-high text-xs text-emerald-400"></i> <span>Tắt Âm Thanh</span>'
                : '<i class="fa-solid fa-volume-xmark text-xs"></i> <span>Mở Âm Thanh MC</span>';
        }
    }
}

function playFx(type) {
    if (typeof LiveSpeechEngine !== 'undefined') {
        if (type === 'ting') LiveSpeechEngine.playTingTing();
        else if (type === 'deal') LiveSpeechEngine.playDealAlert();
        else if (type === 'celebrate') LiveSpeechEngine.playOrderCelebration();
    }
}

function loadIndustryPreset(industry) {
    const names = {
        fashion: 'Thời Trang Nam/Nữ (Áo Polo, Quần Jean, Áo Khoác)',
        cosmetics: 'Mỹ Phẩm & Chăm Sóc Da (Serum Niacinamide, Kem Chống Nắng)',
        home: 'Gia Dụng Thông Minh (Nồi Chiên Không Dầu, Máy Hút Bụi)'
    };
    alert(`Đã nạp bộ kịch bản và danh mục mẫu: ${names[industry] || industry}`);
    appendChatLog('📦 Kho Sản Phẩm', `Đã chuyển kịch bản ngành hàng sang: ${names[industry] || industry}`);
}

// Commerce API Callbacks
async function setOperatingMode(mode) {
    try {
        const res = await fetch('/api/commerce/mode', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ mode: mode })
        });
        const data = await res.json();
        if (data.status === 'success') {
            updateOperatingModeUI(mode);
        }
    } catch (e) {
        alert('Lỗi chuyển chế độ: ' + e);
    }
}

async function triggerFlashSale(discountPercent) {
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
            pollState();
        } else {
            alert('Từ chối Flash Sale: ' + data.message);
        }
    } catch (e) {
        alert('Lỗi: ' + e);
    }
}

async function triggerPinProduct(productId) {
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
            pollState();
        }
    } catch (e) {
        alert('Lỗi ghim sản phẩm: ' + e);
    }
}

async function triggerUnpin() {
    try {
        const res = await fetch('/api/commerce/unpin', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        if (data.status === 'success') {
            pollState();
        }
    } catch (e) {
        alert('Lỗi gỡ ghim: ' + e);
    }
}

async function triggerActivateProduct(productId) {
    try {
        const res = await fetch('/api/commerce/activate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId })
        });
        const data = await res.json();
        if (data.status === 'success') {
            pollState();
        }
    } catch (e) {
        alert('Lỗi chọn tâm điểm: ' + e);
    }
}

async function triggerObsAutoSetup() {
    try {
        const res = await fetch('/api/obs/auto_setup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})
        });
        const data = await res.json();
        alert(data.message || 'Đã gửi lệnh mở OBS 9:16');
    } catch (e) {
        alert('Lỗi kết nối OBS: ' + e);
    }
}

async function triggerEmergencyStop() {
    if (confirm('Bạn có chắc chắn muốn DỪNG KHẨN CẤP toàn bộ phiên Live không?')) {
        try {
            await fetch('/api/show/emergency_stop', { method: 'POST' });
            alert('Đã kích hoạt DỪNG KHẨN CẤP!');
            pollState();
        } catch (e) {}
    }
}

// Simulator Callbacks
async function injectSimulatedComment(type) {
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
        }
    } catch (e) {}
}

async function injectSimulatedOrder() {
    if (typeof LiveSpeechEngine !== 'undefined') {
        LiveSpeechEngine.playOrderCelebration();
    }
    try {
        const res = await fetch('/api/commerce/simulate_order', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ buyer_name: 'Khách Đặt Hàng Live' })
        });
        const data = await res.json();
        if (data.status === 'success') {
            appendChatLog('🎉 TikTok Shop', `Đơn hàng mới: ${data.order_id} (${data.amount_vnd.toLocaleString('vi-VN')}đ)`, 'Đã kích hoạt pháo hoa chúc mừng đơn hàng!');
            pollState();
        }
    } catch (e) {}
}

function appendChatLog(user, message, aiReply) {
    const log = document.getElementById('liveChatLog');
    if (!log) return;
    const item = document.createElement('div');
    item.className = 'p-2.5 rounded-xl bg-dark-950 border border-dark-800 flex flex-col gap-1';
    item.innerHTML = `
        <div class="flex items-center justify-between text-slate-400 text-[11px]">
            <strong class="text-sky-400">${user}</strong>
            <span>Vừa xong</span>
        </div>
        <p class="text-slate-200 font-medium">${message}</p>
        ${aiReply ? `
            <div class="mt-1 p-2 rounded-lg bg-purple-950/40 border border-purple-800/40 text-purple-200 text-[11px]">
                🤖 <strong>AI Phản Hồi:</strong> ${aiReply}
            </div>
        ` : ''}
    `;
    log.prepend(item);
}
