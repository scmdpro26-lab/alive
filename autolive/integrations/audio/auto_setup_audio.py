import asyncio
import ctypes
import os
import sys
import logging

try:
    import sounddevice as sd
except ImportError:
    sd = None

logger = logging.getLogger("autolive.audio_setup")


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def check_vbcable_installed() -> bool:
    """Quét thiết bị âm thanh hệ thống tìm driver VB-Cable."""
    try:
        if sd is None:
            return False
        devices = sd.query_devices()
        # Tìm kiếm thiết bị đầu vào/đầu ra chứa chuỗi nhận diện VB-Cable
        installed_inputs = [
            d['name']
            for d in devices
            if any(x.lower() in str(d['name']).lower() for x in ["cable input", "vb-audio", "virtual cable", "cable output"])
        ]
        return len(installed_inputs) > 0
    except Exception as e:
        logger.error(f"Lỗi khi quét thiết bị âm thanh: {e}")
        return False


def run_silent_installer() -> bool:
    """Kích hoạt trình cài đặt ẩn VB-Cable dưới quyền Administrator."""
    if not is_admin():
        logger.error("Yêu cầu quyền Administrator để cài đặt driver âm thanh ảo!")
        return False
        
    is_64bits = sys.maxsize > 2**32
    installer_name = "VBCABLE_Setup_x64.exe" if is_64bits else "VBCABLE_Setup.exe"
    
    # Xác định đường dẫn tương đối từ autolive/integrations/audio/ đến bin/audio/
    base_dir = os.path.dirname(os.path.abspath(__file__))
    installer_path = os.path.normpath(os.path.join(base_dir, "../../../bin/audio", installer_name))
    
    if not os.path.exists(installer_path):
        logger.error(f"Không tìm thấy file cài đặt tại: {installer_path}")
        return False
        
    try:
        # Gọi ShellExecuteW với động từ 'runas' và tham số ẩn '-i -h'
        logger.info(f"Đang chạy cài đặt ẩn VB-Cable: {installer_name}")
        ret = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", installer_path, "-i -h", os.path.dirname(installer_path), 0
        )
        return ret > 32
    except Exception as e:
        logger.error(f"Lỗi gọi ShellExecuteW: {e}")
        return False


async def verify_and_setup_audio_flow() -> dict:
    """Entrypoint bất đồng bộ điều hướng trạng thái."""
    installed = await asyncio.to_thread(check_vbcable_installed)
    if installed:
        return {"status": "ready", "message": "VB-Cable đã được cài đặt thành công."}
        
    success = await asyncio.to_thread(run_silent_installer)
    if success:
        return {
            "status": "pending_reboot", 
            "message": "Đã chạy cài đặt ẩn VB-Cable thành công. Hệ thống cần khởi động lại hoặc tải lại driver âm thanh."
        }
    else:
        return {
            "status": "error", 
            "message": "Chưa cài đặt VB-Cable và cài đặt tự động thất bại. Hãy khởi chạy ứng dụng bằng quyền Administrator."
        }
