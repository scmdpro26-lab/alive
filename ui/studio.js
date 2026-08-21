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


