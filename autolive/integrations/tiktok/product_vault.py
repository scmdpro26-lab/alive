"""
TikTok Product Vault & Incremental Sync Manager.
Creates and manages local product data vaults for TikTok Live products, storing:
- images/ (high-res product images)
- product_description.md (detailed human-readable specs & USP)
- product_info.json (machine-readable metadata, price, stock, checksums)
Supports incremental comparison so existing assets are never re-downloaded needlessly.
"""

import os
import re
import json
import hashlib
import shutil
import logging
import unicodedata
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ProductVaultManager:
    """
    Manages local filesystem vaults for TikTok Shop Showcase products.
    """

    def __init__(self, base_vault_dir: str = "data/products_vault"):
        self.base_vault_dir = base_vault_dir
        os.makedirs(base_vault_dir, exist_ok=True)

    def _sanitize_filename(self, text: str) -> str:
        """Converts Vietnamese name to a clean, safe ASCII folder name without encoding issues."""
        import unicodedata
        import re
        # Convert Vietnamese characters with diacritics to plain ASCII
        text = text.replace("đ", "d").replace("Đ", "D")
        nfkd = unicodedata.normalize("NFKD", text)
        ascii_text = nfkd.encode("ASCII", "ignore").decode("utf-8").lower().strip()
        clean = re.sub(r"[^\w\s-]", "", ascii_text)
        slug = re.sub(r"[\s_-]+", "_", clean)
        return slug[:40].strip("_")

    def get_product_folder(self, product_id: str, product_name: str) -> str:
        """Returns the absolute or relative path to a product's vault folder."""
        slug = self._sanitize_filename(product_name)
        folder_name = f"{product_id}_{slug}"
        return os.path.join(self.base_vault_dir, folder_name)

    def calculate_product_hash(self, product_data: Dict[str, Any]) -> str:
        """Calculates a deterministic SHA-256 checksum of product commercial parameters."""
        relevant_keys = ["product_id", "name", "base_price_vnd", "price_vnd", "discount_percent", "category", "features"]
        canonical_str = "|".join(str(product_data.get(k, "")) for k in relevant_keys)
        return hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()

    def sync_product_to_vault(self, product_data: Dict[str, Any], source_image_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Synchronizes a single product into its dedicated local folder vault.
        Uses incremental hash comparison to avoid redundant writes.
        """
        product_id = product_data.get("product_id", "UNKNOWN_SKU")
        product_name = product_data.get("name", "Sản phẩm")
        folder_path = self.get_product_folder(product_id, product_name)
        images_dir = os.path.join(folder_path, "images")
        videos_dir = os.path.join(folder_path, "videos")
        os.makedirs(images_dir, exist_ok=True)
        os.makedirs(videos_dir, exist_ok=True)

        info_json_path = os.path.join(folder_path, "product_info.json")
        desc_md_path = os.path.join(folder_path, "product_description.md")

        new_hash = self.calculate_product_hash(product_data)
        now_iso = datetime.now().isoformat()

        # Check existing vault state (Incremental check)
        is_existing = os.path.exists(info_json_path)
        existing_info = {}
        if is_existing:
            try:
                with open(info_json_path, "r", encoding="utf-8") as f:
                    existing_info = json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read existing vault info for {product_id}: {e}")

        existing_hash = existing_info.get("content_hash", "")
        sync_status = "created"

        if is_existing:
            if existing_hash == new_hash and existing_info.get("stock") == product_data.get("stock"):
                sync_status = "unchanged"
            else:
                sync_status = "updated"

        # Handle product thumbnail copy / download / storage
        local_thumb_path = os.path.join(images_dir, "thumbnail.jpg")
        thumb_url = product_data.get("thumbnail_url", "")
        gallery_urls = product_data.get("gallery_urls", [])
        image_sync_status = "MISSING"
        image_warning = None
        saved_gallery_files = []
        
        # Helper function to download or copy an image file
        def _persist_image(url_or_path: str, dest_path: str) -> bool:
            if not url_or_path:
                return False
            if url_or_path.startswith("http://") or url_or_path.startswith("https://"):
                try:
                    import urllib.request
                    import urllib.parse
                    parsed = urllib.parse.urlparse(url_or_path)
                    hostname = (parsed.hostname or "").lower()
                    # Whitelist TikTok & CDN domains only
                    allowed_cdn = ("tiktok.com", "ibyteimg.com", "tiktokcdn.com", "tiktokcdn-us.com", "byteoversea.com", "akamaized.net")
                    if not any(hostname == a or hostname.endswith("." + a) for a in allowed_cdn):
                        logger.warning(f"⛔ SSRF: Blocked image download from untrusted host: {hostname}")
                        return False

                    req = urllib.request.Request(
                        url_or_path,
                        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
                    )
                    with urllib.request.urlopen(req, timeout=4) as response:
                        img_bytes = response.read()
                        with open(dest_path, "wb") as f_out:
                            f_out.write(img_bytes)
                    return True
                except Exception as ex:
                    logger.warning(f"Could not download image {url_or_path}: {ex}")
                    return False
            else:
                src = url_or_path
                if src.startswith("/assets/images/"):
                    src = os.path.join("ui", src.lstrip("/"))
                if os.path.exists(src):
                    try:
                        shutil.copy2(src, dest_path)
                        return True
                    except Exception as ex:
                        logger.warning(f"Could not copy image {src} to {dest_path}: {ex}")
                return False

        # 1. Persist Primary Thumbnail / Hero Image
        if not os.path.exists(local_thumb_path) or source_image_path or thumb_url.startswith("http"):
            src = source_image_path or thumb_url
            success = _persist_image(src, local_thumb_path)
            if success:
                image_sync_status = "DOWNLOADED" if thumb_url.startswith("http") else "COPIED"
            else:
                image_sync_status = "MISSING"
                image_warning = f"Chưa thể tải ảnh tự động cho '{product_name}'. Bạn có thể bấm 'Tải Lên Bộ Ảnh Thật' để chọn ảnh từ máy."
        else:
            image_sync_status = "EXISTING"

        # 2. Persist Full Product Gallery Images (Macro B-roll, Try-On, Specs)
        for g_idx, g_url in enumerate(gallery_urls, start=1):
            g_dest = os.path.join(images_dir, f"gallery_{g_idx}.jpg")
            if not os.path.exists(g_dest) or g_url.startswith("http"):
                if _persist_image(g_url, g_dest):
                    saved_gallery_files.append(f"images/gallery_{g_idx}.jpg")
            else:
                saved_gallery_files.append(f"images/gallery_{g_idx}.jpg")

        # Discover all images currently in images_dir
        all_local_images = []
        if os.path.exists(images_dir):
            for img_f in sorted(os.listdir(images_dir)):
                if img_f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    all_local_images.append(f"images/{img_f}")

        # Discover all videos currently in videos_dir
        all_local_videos = []
        if os.path.exists(videos_dir):
            for vid_f in sorted(os.listdir(videos_dir)):
                if vid_f.lower().endswith((".mp4", ".webm", ".mov", ".mkv")):
                    all_local_videos.append(f"videos/{vid_f}")

        # Write or update product_info.json
        vault_metadata = {
            "product_id": product_id,
            "name": product_name,
            "base_price_vnd": product_data.get("base_price_vnd", 0.0),
            "price_vnd": product_data.get("price_vnd", 0.0),
            "discount_percent": product_data.get("discount_percent", 0),
            "stock": product_data.get("stock", 0),
            "category": product_data.get("category", "Chung"),
            "features": product_data.get("features", ""),
            "veo3_prompt": product_data.get("veo3_prompt", ""),
            "content_hash": new_hash,
            "local_thumbnail_path": local_thumb_path,
            "image_sync_status": image_sync_status,
            "image_warning": image_warning,
            "gallery_images": all_local_images,
            "total_images_in_vault": len(all_local_images),
            "videos": all_local_videos,
            "total_videos_in_vault": len(all_local_videos),
            "relative_thumbnail_url": product_data.get("thumbnail_url", "/assets/images/polo.jpg"),
            "last_synced_at": now_iso,
            "sync_status": sync_status,
        }

        with open(info_json_path, "w", encoding="utf-8") as f:
            json.dump(vault_metadata, f, ensure_ascii=False, indent=2)

        # Write human-readable product_description.md
        base_p = product_data.get("base_price_vnd", 0.0)
        sale_p = product_data.get("price_vnd", 0.0)
        disc_p = product_data.get("discount_percent", 0)
        stock_n = product_data.get("stock", 0)
        cat = product_data.get("category", "Thời Trang")
        features = product_data.get("features", "Chất liệu cao cấp")

        gallery_md_lines = "\n".join([f"- **Ảnh {i+1}:** `{p}`" for i, p in enumerate(all_local_images)])
        video_md_lines = "\n".join([f"- **Video {i+1}:** `{v}`" for i, v in enumerate(all_local_videos)])

        md_content = f"""# {product_name}

## 🏷️ Thông Tin Thương Mại TikTok Shop
- **Mã Sản Phẩm (SKU ID):** `{product_id}`
- **Danh Mục Ngành Hàng:** {cat}
- **Giá Niêm Yết:** {base_p:,.0f} VNĐ
- **Giá Ưu Đãi Flash Sale:** **{sale_p:,.0f} VNĐ** (Giảm **{disc_p}%**)
- **Tồn Kho Thực Tế:** {stock_n:,} sản phẩm
- **Thời Điểm Đồng Bộ:** {now_iso}

---

## ✨ Điểm Nổi Bật & Công Năng Thực Tế (USP & Affordance)
{features}

---

## 📸 Toàn Bộ Bộ Ảnh Thực Tế Trong Kho (Full Product Vault Gallery)
{gallery_md_lines if gallery_md_lines else "- Chưa có ảnh trong kho. Hãy bấm 'Tải Lên Bộ Ảnh Thật' để bổ sung."}

---

## 🎥 Danh Sách Video Sản Phẩm Theo Bối Cảnh (Context Videos)
{video_md_lines if video_md_lines else "- Chưa có video riêng trong kho. Hệ thống tự động dùng video người mẫu chuẩn."}

---

## 🎬 Nguyên Liệu Tạo Video Veo 3 & Giọng Đọc
- **Ảnh Gốc Đại Diện:** `images/thumbnail.jpg`
- **Gợi Ý Prompt Veo 3:**
> {product_data.get('veo3_prompt', 'Cinematic 9:16 vertical commercial video')}

---
*Nguồn dữ liệu: Tự động trích xuất và đồng bộ từ TikTok Shop Showcase.*
"""
        with open(desc_md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        return {
            "product_id": product_id,
            "folder_path": folder_path,
            "status": sync_status,
            "metadata": vault_metadata,
        }

    def get_product_vault(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves vault data for a specific product ID."""
        for entry in os.listdir(self.base_vault_dir):
            full_p = os.path.join(self.base_vault_dir, entry)
            if os.path.isdir(full_p) and entry.startswith(f"{product_id}_"):
                info_p = os.path.join(full_p, "product_info.json")
                if os.path.exists(info_p):
                    try:
                        with open(info_p, "r", encoding="utf-8") as f:
                            return json.load(f)
                    except Exception as e:
                        logger.error(f"Error reading vault {info_p}: {e}")
        return None

    def _sanitize_product_id(self, product_id: str) -> str:
        """Sanitizes product_id to prevent Path Traversal attacks (e.g. ../../tmp)."""
        import re
        # Allow only alphanumeric, underscore, and hyphen
        clean_id = re.sub(r"[^\w\-]", "", str(product_id).strip())
        if not clean_id or clean_id.startswith(".") or ".." in product_id:
            raise ValueError(f"Invalid or unsafe product_id: '{product_id}'")
        return clean_id

    def get_product_folder_by_id(self, product_id: str) -> Optional[str]:
        """Finds the folder path for a given product_id within base_vault_dir boundary."""
        safe_id = self._sanitize_product_id(product_id)
        if not os.path.exists(self.base_vault_dir):
            return None
        base_path = Path(self.base_vault_dir).resolve()
        for entry in os.listdir(self.base_vault_dir):
            full_p = (base_path / entry).resolve()
            if not full_p.is_relative_to(base_path):
                continue
            if os.path.isdir(full_p) and (entry.startswith(f"{safe_id}_") or entry == safe_id):
                return str(full_p)
        return None

    def save_product_image_bytes(self, product_id: str, image_bytes: bytes, filename: str = "thumbnail.jpg") -> Dict[str, Any]:
        """
        Saves raw image bytes uploaded by user into the product vault's images/ folder.
        Guaranteed to stay strictly inside base_vault_dir.
        """
        safe_id = self._sanitize_product_id(product_id)
        # Sanitize filename
        safe_filename = os.path.basename(filename)
        if not safe_filename or ".." in safe_filename or safe_filename.startswith("."):
            safe_filename = "thumbnail.jpg"

        base_path = Path(self.base_vault_dir).resolve()
        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            # Create a default folder safely inside base_vault_dir
            folder_path = (base_path / f"{safe_id}_custom").resolve()
            if not folder_path.is_relative_to(base_path):
                raise PermissionError("Path Traversal Attempt Blocked")
            os.makedirs(folder_path, exist_ok=True)
            folder = str(folder_path)

        images_dir = (Path(folder) / "images").resolve()
        if not images_dir.is_relative_to(base_path):
            raise PermissionError("Path Traversal Attempt Blocked")
        os.makedirs(images_dir, exist_ok=True)

        img_path = (images_dir / safe_filename).resolve()
        if not img_path.is_relative_to(base_path):
            raise PermissionError("Path Traversal Attempt Blocked")

        with open(img_path, "wb") as f:
            f.write(image_bytes)

        # Update product_info.json if exists
        info_json_path = os.path.join(folder, "product_info.json")
        if os.path.exists(info_json_path):
            try:
                with open(info_json_path, "r", encoding="utf-8") as f:
                    info = json.load(f)
                info["local_thumbnail_path"] = str(img_path)
                info["custom_image_uploaded_at"] = datetime.now().isoformat()
                with open(info_json_path, "w", encoding="utf-8") as f:
                    json.dump(info, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logger.warning(f"Could not update product_info.json with new image: {e}")

        return {
            "status": "success",
            "product_id": safe_id,
            "saved_path": str(img_path),
            "image_url": f"/api/vault/image/{safe_id}?t={int(datetime.now().timestamp())}",
        }

    def save_product_gallery_images(self, product_id: str, image_bytes_list: List[bytes]) -> Dict[str, Any]:
        """Saves multiple product gallery images into the product's images/ vault directory."""
        safe_id = self._sanitize_product_id(product_id)
        base_path = Path(self.base_vault_dir).resolve()
        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            folder_path = (base_path / f"{safe_id}_custom_product").resolve()
            if not folder_path.is_relative_to(base_path):
                raise PermissionError("Path Traversal Attempt Blocked")
            os.makedirs(folder_path, exist_ok=True)
            folder = str(folder_path)

        images_dir = (Path(folder) / "images").resolve()
        if not images_dir.is_relative_to(base_path):
            raise PermissionError("Path Traversal Attempt Blocked")
        os.makedirs(images_dir, exist_ok=True)

        saved_urls = []
        for idx, img_data in enumerate(image_bytes_list, start=1):
            fname = "thumbnail.jpg" if idx == 1 else f"gallery_{idx-1}.jpg"
            fpath = (images_dir / fname).resolve()
            if not fpath.is_relative_to(base_path):
                raise PermissionError("Path Traversal Attempt Blocked")
            with open(fpath, "wb") as f:
                f.write(img_data)
            saved_urls.append(f"/api/vault/image/{safe_id}/{fname}?t={int(datetime.now().timestamp())}")

        # Update product_info.json
        info_json_path = os.path.join(folder, "product_info.json")
        if os.path.exists(info_json_path):
            try:
                with open(info_json_path, "r", encoding="utf-8") as f:
                    info = json.load(f)
                all_imgs = [f"images/{f}" for f in sorted(os.listdir(images_dir)) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
                info["gallery_images"] = all_imgs
                info["total_images_in_vault"] = len(all_imgs)
                info["custom_gallery_uploaded_at"] = datetime.now().isoformat()
                with open(info_json_path, "w", encoding="utf-8") as f:
                    json.dump(info, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logger.warning(f"Could not update product_info.json with gallery images: {e}")

        return {
            "status": "success",
            "product_id": safe_id,
            "total_saved": len(saved_urls),
            "gallery_urls": saved_urls,
        }

    def save_product_video_bytes(
        self,
        product_id: str,
        video_bytes: bytes,
        filename: str = "video_1_hook.mp4",
        segment_tag: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Saves raw video bytes into the product vault's videos/ folder.
        Guaranteed to stay strictly inside base_vault_dir boundary (Path Traversal Proof).
        """
        safe_id = self._sanitize_product_id(product_id)
        safe_filename = os.path.basename(filename)
        if not safe_filename or ".." in safe_filename or safe_filename.startswith("."):
            safe_filename = "video_1.mp4"

        base_path = Path(self.base_vault_dir).resolve()
        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            folder_path = (base_path / f"{safe_id}_custom").resolve()
            if not folder_path.is_relative_to(base_path):
                raise PermissionError("Path Traversal Attempt Blocked")
            os.makedirs(folder_path, exist_ok=True)
            folder = str(folder_path)

        videos_dir = (Path(folder) / "videos").resolve()
        if not videos_dir.is_relative_to(base_path):
            raise PermissionError("Path Traversal Attempt Blocked")
        os.makedirs(videos_dir, exist_ok=True)

        vid_path = (videos_dir / safe_filename).resolve()
        if not vid_path.is_relative_to(base_path):
            raise PermissionError("Path Traversal Attempt Blocked")

        with open(vid_path, "wb") as f:
            f.write(video_bytes)

        # Update product_info.json if exists
        info_json_path = os.path.join(folder, "product_info.json")
        if os.path.exists(info_json_path):
            try:
                with open(info_json_path, "r", encoding="utf-8") as f:
                    info = json.load(f)
                all_vids = [
                    f"videos/{f}"
                    for f in sorted(os.listdir(videos_dir))
                    if f.lower().endswith((".mp4", ".webm", ".mov", ".mkv"))
                ]
                info["videos"] = all_vids
                info["total_videos_in_vault"] = len(all_vids)
                info["last_video_uploaded_at"] = datetime.now().isoformat()
                with open(info_json_path, "w", encoding="utf-8") as f:
                    json.dump(info, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logger.warning(f"Could not update product_info.json with new video: {e}")

        return {
            "status": "success",
            "product_id": safe_id,
            "filename": safe_filename,
            "saved_path": str(vid_path),
            "video_url": f"/api/vault/video/{safe_id}/{safe_filename}",
            "segment_tag": segment_tag,
        }

    def save_product_video_file(
        self,
        product_id: str,
        src_file_path: str,
        target_filename: Optional[str] = None,
        segment_tag: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Copies an existing local video file into the product's videos/ vault directory."""
        if not os.path.exists(src_file_path):
            raise FileNotFoundError(f"Source video file not found: {src_file_path}")

        fname = target_filename or os.path.basename(src_file_path)
        with open(src_file_path, "rb") as f:
            data = f.read()
        return self.save_product_video_bytes(product_id, data, filename=fname, segment_tag=segment_tag)

    def get_product_video_path(self, product_id: str, filename: str = "video_1.mp4") -> Optional[str]:
        """Gets local absolute file path of specific video for product_id."""
        try:
            safe_id = self._sanitize_product_id(product_id)
        except ValueError:
            return None

        safe_filename = os.path.basename(filename)
        if not safe_filename or ".." in safe_filename or safe_filename.startswith("."):
            safe_filename = "video_1.mp4"

        base_path = Path(self.base_vault_dir).resolve()
        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            return None

        vid_p = (Path(folder) / "videos" / safe_filename).resolve()
        if not vid_p.is_relative_to(base_path):
            return None

        if vid_p.exists() and vid_p.is_file():
            return str(vid_p)

        # Fallback to any first video in videos/ directory if specific requested file doesn't exist
        videos_dir = Path(folder) / "videos"
        if videos_dir.exists():
            for v_file in sorted(os.listdir(videos_dir)):
                if v_file.lower().endswith((".mp4", ".webm", ".mov")):
                    candidate = (videos_dir / v_file).resolve()
                    if candidate.is_relative_to(base_path) and candidate.exists():
                        return str(candidate)

        return None

    def list_product_videos(self, product_id: str) -> List[Dict[str, Any]]:
        """Lists all video assets available in the vault for a given product."""
        try:
            safe_id = self._sanitize_product_id(product_id)
        except ValueError:
            return []

        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            return []

        videos_dir = os.path.join(folder, "videos")
        if not os.path.exists(videos_dir):
            return []

        result = []
        for vid_f in sorted(os.listdir(videos_dir)):
            if vid_f.lower().endswith((".mp4", ".webm", ".mov", ".mkv")):
                fpath = os.path.join(videos_dir, vid_f)
                result.append({
                    "filename": vid_f,
                    "size_bytes": os.path.getsize(fpath) if os.path.exists(fpath) else 0,
                    "video_url": f"/api/vault/video/{safe_id}/{vid_f}",
                    "relative_path": f"videos/{vid_f}",
                })
        return result

    def resolve_smart_segment_videos(
        self,
        product_id: str,
        default_fallback_map: Optional[Dict[int, str]] = None,
    ) -> Dict[int, Dict[str, Any]]:
        """
        Intelligently maps 4 live broadcast segments (1: Hook, 2: Closeup, 3: Try-on/Model, 4: CTA/Deal)
        to the most appropriate video file available in the product vault's videos/ directory.

        Keyword Matching Rules:
          - Segment 1 (Hook / Intro / Overview): 'hook', 'intro', 'mo_dau', 'tong_quan', 'overview', '1', 'seg1'
          - Segment 2 (Closeup / Fabric / Specs): 'closeup', 'can_canh', 'chat_vai', 'fabric', 'chi_tiet', 'detail', '2', 'seg2'
          - Segment 3 (Try-On / Model / On-Body): 'tryon', 'mac_thu', 'model', 'form', 'len_form', 'on_body', '3', 'seg3'
          - Segment 4 (CTA / Deal / Flash Sale): 'cta', 'chot_don', 'sale', 'flash_sale', 'deal', 'voucher', 'gio_hang', '4', 'seg4'

        Fallback Rules:
          - If matching video found for segment: use `/api/vault/video/{product_id}/{filename}`
          - If only 1 video in vault: use it for all 4 segments.
          - If no video in vault: fallback gracefully to real human host videos (`/assets/videos/...`).
        """
        fallbacks = default_fallback_map or {
            1: "/assets/videos/video1.mp4",
            2: "/assets/videos/1.mp4",
            3: "/assets/videos/2.mp4",
            4: "/assets/videos/3.mp4",
        }

        videos = self.list_product_videos(product_id)
        if not videos:
            # Zero videos in vault -> return default standard human footage map
            return {
                seg: {
                    "video_url": fallbacks.get(seg, "/assets/videos/video1.mp4"),
                    "source": "DEFAULT_FALLBACK",
                    "filename": None,
                    "broll_layout": "FULL_SCREEN",
                }
                for seg in (1, 2, 3, 4)
            }

        # If only 1 video available in vault, map it across all 4 segments
        if len(videos) == 1:
            v_url = videos[0]["video_url"]
            v_name = videos[0]["filename"]
            return {
                seg: {
                    "video_url": v_url,
                    "source": "PRODUCT_VAULT_SINGLE",
                    "filename": v_name,
                    "broll_layout": "FULL_SCREEN",
                }
                for seg in (1, 2, 3, 4)
            }

        # Define keyword signatures for 4 segments (matched against filename stem without .mp4 extension)
        segment_keywords = {
            1: ["hook", "intro", "mo_dau", "tong_quan", "overview", "video_1", "video1", "seg_1", "seg1", "1_"],
            2: ["closeup", "can_canh", "chat_vai", "fabric", "chi_tiet", "detail", "video_2", "video2", "seg_2", "seg2", "2_"],
            3: ["tryon", "mac_thu", "model", "form", "len_form", "on_body", "video_3", "video3", "seg_3", "seg3", "3_"],
            4: ["cta", "chot_don", "flash_sale", "deal", "voucher", "gio_hang", "video_4", "video4", "seg_4", "seg4", "4_"],
        }

        resolved: Dict[int, Dict[str, Any]] = {}
        used_filenames = set()

        # Pass 1: Strict keyword match against filename stem
        for seg_idx, kws in segment_keywords.items():
            for v in videos:
                if v["filename"] in used_filenames:
                    continue
                stem = os.path.splitext(v["filename"].lower())[0]
                tokens = re.split(r"[_\-\s\.]+", stem)
                # Match if keyword is substring or exact token match
                if any(kw in stem for kw in kws) or str(seg_idx) in tokens:
                    resolved[seg_idx] = {
                        "video_url": v["video_url"],
                        "source": "PRODUCT_VAULT_EXACT_MATCH",
                        "filename": v["filename"],
                        "broll_layout": "FULL_SCREEN",
                    }
                    used_filenames.add(v["filename"])
                    break

        # Pass 2: Fill remaining segments by distributing remaining videos or cycling
        remaining_videos = [v for v in videos if v["filename"] not in used_filenames]
        for seg_idx in (1, 2, 3, 4):
            if seg_idx not in resolved:
                if remaining_videos:
                    chosen = remaining_videos.pop(0)
                    resolved[seg_idx] = {
                        "video_url": chosen["video_url"],
                        "source": "PRODUCT_VAULT_DISTRIBUTED",
                        "filename": chosen["filename"],
                        "broll_layout": "FULL_SCREEN",
                    }
                else:
                    # Cycle through available vault videos
                    chosen = videos[(seg_idx - 1) % len(videos)]
                    resolved[seg_idx] = {
                        "video_url": chosen["video_url"],
                        "source": "PRODUCT_VAULT_CYCLED",
                        "filename": chosen["filename"],
                        "broll_layout": "FULL_SCREEN",
                    }

        return resolved

    def get_product_image_path(self, product_id: str, filename: str = "thumbnail.jpg") -> Optional[str]:
        """Gets local file path of specific image for product_id."""
        try:
            safe_id = self._sanitize_product_id(product_id)
        except ValueError:
            return None
        safe_filename = os.path.basename(filename)
        if not safe_filename or ".." in safe_filename or safe_filename.startswith("."):
            safe_filename = "thumbnail.jpg"

        base_path = Path(self.base_vault_dir).resolve()
        folder = self.get_product_folder_by_id(safe_id)
        if not folder:
            return None

        img_p = (Path(folder) / "images" / safe_filename).resolve()
        if not img_p.is_relative_to(base_path):
            return None

        if img_p.exists() and img_p.is_file():
            return str(img_p)

        # Fallback to thumbnail.jpg if requested gallery item doesn't exist
        fallback_p = (Path(folder) / "images" / "thumbnail.jpg").resolve()
        if fallback_p.is_relative_to(base_path) and fallback_p.exists() and fallback_p.is_file():
            return str(fallback_p)
        return None

    def list_all_vaults(self) -> List[Dict[str, Any]]:
        """Lists all synchronized product vaults currently on disk."""
        vaults = []
        if not os.path.exists(self.base_vault_dir):
            return vaults

        for entry in sorted(os.listdir(self.base_vault_dir)):
            full_p = os.path.join(self.base_vault_dir, entry)
            if os.path.isdir(full_p):
                info_p = os.path.join(full_p, "product_info.json")
                if os.path.exists(info_p):
                    try:
                        with open(info_p, "r", encoding="utf-8") as f:
                            vaults.append(json.load(f))
                    except Exception as e:
                        logger.warning(f"Could not load vault item {info_p}: {e}")
        return vaults
