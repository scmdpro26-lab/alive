# S-Live Audio & Speech Subsystem: VieNeu-TTS Offline Integration Specification

## 1. Executive Summary & Licensing Compliance
- **Subsystem:** Text-To-Speech (TTS) & Voice Synthesis Provider
- **Primary Engine:** On-Device Offline Neural TTS (`VieNeu-TTS` by `@pnnbao97`, PyPI package `vieneu`)
- **Software & SDK License:** **Apache License 2.0**
- **Model Checkpoints License Policy:** **Apache License 2.0** (Certified for commercial live-commerce deployments on v2/v3 models).
- **Secondary Failover Engine:** Microsoft Edge Neural Cloud TTS / Google TTS Fallback (`EdgeTTSProvider`)
- **Resilience Guarantee:** 100% Uptime, Zero Silence on stream, Automatic Circuit Breaker.

---

## 2. Architecture & Data Flow

```text
                                  ┌───────────────────────────────┐
                                  │      Viewer Comment / Event   │
                                  └───────────────┬───────────────┘
                                                  │
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │    LiveBrain / ResponsePlanner│
                                  │  (Maps to Semantic Intent ID) │
                                  └───────────────┬───────────────┘
                                                  │
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │       VNTextNormalizer        │
                                  │ (Prices, SKUs, Sizing, Slang) │
                                  └───────────────┬───────────────┘
                                                  │
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │    Stage 1: Canonical Cache   │──(Hit 0ms)──► AudioDirector Output
                                  └───────────────┬───────────────┘
                                                  │ (Miss)
                                                  ▼
                        ┌──────────────────────────────────────────────────┐
                        │              ResilientTTSProvider                │
                        │                                                  │
                        │  Primary (Timeout: 1.2s):                        │
                        │  • VieNeuLocalProvider (ONNX CPU / 2 Threads)    │
                        │                                                  │
                        │  Secondary Failover (Circuit Breaker):           │
                        │  • EdgeTTSProvider (Cloud Edge Neural Voice)     │
                        └─────────────────────────┬────────────────────────┘
                                                  │
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │         AudioDirector         │
                                  │  (MC Bus Priority 3 / Ducking)│
                                  └───────────────┬───────────────┘
                                                  │
                                                  ▼
                                  ┌───────────────────────────────┐
                                  │  Live Stream / OBS / Avatar   │
                                  └───────────────────────────────┘
```

---

## 3. Resource Contention & Thread Management
1. **CPU Thread Affinity:**
   - ONNX Runtime intra-op threads constrained to `intra_op_num_threads = 2` (Max 35% total CPU headroom).
   - Prevents OBS Studio NVENC/x264 video frame drops.
2. **Worker Pool Isolation:**
   - Inference tasks isolated in `ThreadPoolExecutor(max_workers=2, thread_name_prefix="vieneu_worker")`.
   - Never blocks FastAPI AsyncIO main event loop.
3. **Queueing Latency Mitigation:**
   - `CommentBurstAggregator` (2.0s sliding window) collapses $N$ burst comments into 1 synthesis task, eliminating thread starvation ($N \rightarrow 1$).

---

## 4. Multi-Tier Caching Matrix
- **Tier 1 (Static Pre-warm):** 4 timeline segments & top 5 order celebration audio pre-rendered into RAM at startup (0ms latency).
- **Tier 2 (Canonical Intent Cache):** Keyed by `Intent_ID:Dynamic_Var` (e.g. `TPL_PRICE_POLO:199000`), achieving >85% hit rate during live traffic.
- **Tier 3 (Realtime Local Inference):** Only bespoke, dynamic viewer names are synthesized on-the-fly.

---

## 5. Circuit Breaker & Fail-Safe Specification
- **Timeout Threshold:** 1.2 seconds.
- **Failure Threshold:** 3 consecutive failures trips the Circuit Breaker to OPEN state.
- **Failover Routing:** 100% traffic automatically routed to `EdgeTTSProvider` for 30.0 seconds before attempting probe reset.
