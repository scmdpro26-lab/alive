/**
 * SCMD AI Live Studio - Client Engine (v2.0)
 * 1-Click Sample Presets, Drag & Drop Video, Unified Persona Lock & Live Readiness Check.
 */

let selectedTone = 'VIRAL_GENZ';
let selectedPersona = 'MAI_LINH';
let studioMC = null;
let currentCampaignPlan = null;

// Independent video storage per segment (1, 2, 3, 4)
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
    
    // Restore uploaded videos from persistent IndexedDB
    for (let i = 1; i <= 4; i++) {
        try {
            const item = await getVideoBlob(`segment_video_${i}`);
            if (item && item.blob) {
                const objectUrl = URL.createObjectURL(item.blob);
                uploadedVideos[i] = {
                    name: item.meta?.name || `video_seg_${i}.mp4`,
                    url: objectUrl,
                    duration: item.meta?.duration || (i === 2 ? 5.0 : (i === 3 ? 4.5 : 3.5)),
                    layout: item.meta?.layout || 'FULL_SCREEN',
                    blob: item.blob
                };
                const statusEl = document.getElementById(`video-status-${i}`);
                if (statusEl) {
                    statusEl.innerText = `✓ ${item.meta?.name || 'Đã nạp video'} (${uploadedVideos[i].duration}s)`;
                    statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
                }
                const sel = document.getElementById(`layout-select-${i}`);
                if (sel && item.meta?.layout) sel.value = item.meta.layout;
            }
        } catch (e) {
            console.warn(`Could not restore video for segment ${i}:`, e);
        }
    }
    
    // Default preview segment 1
    previewSegment(1);
});

// ⚡ 1-Click Sample Presets for End-User
function loadSamplePreset(presetType) {
    const presets = {
        polo: {
            name: "Áo Polo Thể Thao Nam Cao Cấp",
            price: 399000,
            discount: 35,
            persona: "MAI_LINH",
            tone: "VIRAL_GENZ",
            features: "Vải cá sấu cotton 100% co giãn 4 chiều, thấm hút mồ hôi, không xù lông, form regular fit tôn dáng"
        },
        jacket: {
            name: "Áo Khoác Gió Nam Chống Nước Lá Sen",
            price: 450000,
            discount: 40,
            persona: "DUC_ANH",
            tone: "FAST_CLEARANCE",
            features: "Chống nước tuyệt đối hiệu ứng lá sen, lót lông cừu siêu ấm, khóa zip chống gỉ, đủ size từ 50-85kg"
        },
        cosmetics: {
            name: "Son Kem Lì Mịn Môi Kháng Nước 24H",
            price: 250000,
            discount: 50,
            persona: "HA_MY",
            tone: "VIRAL_GENZ",
            features: "Chất son velvet mịn nhẹ như nhung, không lem trôi khi ăn uống, bảng màu trendy tôn mọi tone da"
        },
        headphone: {
            name: "Tai Nghe Bluetooth Không Dây Chống Ồn ANC",
            price: 590000,
            discount: 30,
            persona: "MINH_QUAN",
            tone: "ELEGANT_LUXURY",
            features: "Công nghệ chống ồn chủ động ANC 35dB, thời lượng pin 40 giờ liên tục, âm bass uy lực, bluetooth 5.3"
        }
    };

    const p = presets[presetType];
    if (!p) return;

    document.getElementById('aiProdName').value = p.name;
    document.getElementById('aiProdPrice').value = p.price;
    document.getElementById('aiProdDiscount').value = p.discount;
    document.getElementById('aiProdFeatures').value = p.features;

    selectPersona(p.persona);
    selectTone(p.tone);
    showToast(`⚡ Đã nạp mẫu "${p.name}" thành công!`);
}

// 🎬 Auto-load real human MC video samples for 1-click test
async function loadSampleRealVideos() {
    const sampleList = [
        { seg: 1, name: 'video1.mp4', url: '/assets/videos/video1.mp4', duration: 5.0 },
        { seg: 2, name: '1.mp4', url: '/assets/videos/1.mp4', duration: 6.0 },
        { seg: 3, name: '2.mp4', url: '/assets/videos/2.mp4', duration: 5.5 },
        { seg: 4, name: '3.mp4', url: '/assets/videos/3.mp4', duration: 4.5 }
    ];
    for (const item of sampleList) {
        try {
            const res = await fetch(item.url);
            if (res.ok) {
                const blob = await res.blob();
                if (typeof saveVideoBlob === 'function') {
                    await saveVideoBlob(`segment_video_${item.seg}`, blob, {
                        name: item.name,
                        duration: item.duration,
                        layout: 'FULL_SCREEN'
                    });
                }
                uploadedVideos[item.seg] = {
                    name: item.name,
                    url: URL.createObjectURL(blob),
                    duration: item.duration,
                    layout: 'FULL_SCREEN',
                    blob: blob
                };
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
    showToast('✨ Đã nạp sẵn 4 Video Người Thật vào cả 4 phân đoạn!');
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
        if (uploadedVideos[segmentIndex].blob) {
            await saveVideoBlob(`segment_video_${segmentIndex}`, uploadedVideos[segmentIndex].blob, {
                name: uploadedVideos[segmentIndex].name,
                layout: newLayout,
                duration: uploadedVideos[segmentIndex].duration
            });
        }
    }
    previewSegment(segmentIndex);
}

async function generateThinkZeroCampaign() {
    const name = document.getElementById('aiProdName')?.value || 'Áo Khoác Gió Nam Chống Nước';
    const price = parseFloat(document.getElementById('aiProdPrice')?.value || '399000');
    const discount = parseInt(document.getElementById('aiProdDiscount')?.value || '35');
    const features = document.getElementById('aiProdFeatures')?.value || '';

    const btn = document.getElementById('btnGenerate');
    if (btn) btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>ĐANG ĐỒNG BỘ PROMPT & KỊCH BẢN...</span>';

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
            renderGeneratedCampaign(data);
        }
    } catch (e) {
        console.error('Failed to generate campaign:', e);
    } finally {
        if (btn) btn.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i> <span>1-CLICK TẠO KỊCH BẢN & PROMPT ĐỒNG BỘ</span>';
    }
}

function renderGeneratedCampaign(plan) {
    if (!plan || !plan.segments) return;

    plan.segments.forEach((seg, idx) => {
        const i = idx + 1;
        const inputEl = document.getElementById(`script-${i}`);
        const promptEl = document.getElementById(`prompt-${i}`);
        const titleEl = document.getElementById(`title-${i}`);
        if (inputEl) inputEl.value = seg.script_vietnamese;
        if (promptEl) promptEl.innerText = seg.veo3_prompt;
        if (titleEl) titleEl.innerText = seg.title;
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
}

async function processVideoFile(segmentIndex, file) {
    const objectUrl = URL.createObjectURL(file);
    const sel = document.getElementById(`layout-select-${segmentIndex}`);
    const layout = sel ? sel.value : 'FULL_SCREEN';
    const duration = segmentIndex === 2 ? 5.0 : (segmentIndex === 3 ? 4.5 : 3.5);

    uploadedVideos[segmentIndex] = {
        name: file.name,
        url: objectUrl,
        duration: duration,
        layout: layout,
        blob: file
    };

    // Save to cross-page persistent IndexedDB
    await saveVideoBlob(`segment_video_${segmentIndex}`, file, {
        name: file.name,
        layout: layout,
        duration: duration
    });

    const statusEl = document.getElementById(`video-status-${segmentIndex}`);
    if (statusEl) {
        statusEl.innerText = `✓ ${file.name} (Auto-Trim ${duration}s)`;
        statusEl.className = 'text-[11px] text-emerald-400 font-mono font-bold';
    }

    showToast(`🎬 Đã nạp video cho Phân đoạn ${segmentIndex}: ${file.name}`);
    previewSegment(segmentIndex);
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

    const stateMock = {
        current_segment_title: document.getElementById(`title-${segmentIndex}`)?.innerText || `Phân đoạn ${segmentIndex}`,
        current_segment_video_url: null,
        current_segment_broll_layout: 'FULL_SCREEN'
    };

    if (typeof LiveLayoutEngine !== 'undefined') {
        LiveLayoutEngine.apply({
            canvasEl: canvasEl,
            videoEl: liveVideo,
            pipContainer: pipContainer,
            pipVideoEl: pipVideo,
            bubbleEl: subtitleEl
        }, stateMock, uploadedVideos);
    }
}

async function applyAllToLive() {
    const name = document.getElementById('aiProdName')?.value || 'Áo Khoác Gió Nam Chống Nước';
    const price = parseFloat(document.getElementById('aiProdPrice')?.value || '399000');
    const discount = parseInt(document.getElementById('aiProdDiscount')?.value || '35');

    const segments = [];
    for (let i = 1; i <= 4; i++) {
        const title = document.getElementById(`title-${i}`)?.innerText || `Phân đoạn ${i}`;
        const script = document.getElementById(`script-${i}`)?.value || '';
        const layoutSel = document.getElementById(`layout-select-${i}`)?.value || 'FULL_SCREEN';
        const vidItem = uploadedVideos[i];

        segments.push({
            segment_id: `seg_${i}`,
            title: title,
            script_text: script,
            duration_s: vidItem?.duration || (i === 2 ? 5.0 : (i === 3 ? 4.5 : 3.5)),
            video_clip_id: vidItem ? `clip_seg_${i}_veo3` : null,
            broll_layout: layoutSel
        });
    }

    try {
        const res = await fetch('/api/timeline/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_name: name,
                price: price,
                discount_percent: discount,
                segments: segments
            })
        });

        if (res.ok) {
            showToast("🚀 ĐÃ ĐỒNG BỘ THÀNH CÔNG VÀO PHÒNG LIVE!");
            setTimeout(() => {
                window.location.href = '/';
            }, 800);
        }
    } catch (e) {
        console.error('Failed to sync timeline:', e);
        showToast("❌ Lỗi đồng bộ: Vui lòng thử lại!");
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
