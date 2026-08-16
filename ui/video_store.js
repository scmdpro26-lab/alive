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
