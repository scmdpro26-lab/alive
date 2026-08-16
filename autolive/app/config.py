"""
Application Configuration.
"""

from dataclasses import dataclass
import os


@dataclass
class AppConfig:
    app_name: str = "AI Auto Live Commerce Platform"
    version: str = "1.1.0"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    ui_dir: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ui")
