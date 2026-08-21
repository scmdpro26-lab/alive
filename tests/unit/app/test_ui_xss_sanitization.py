"""
Unit tests verifying XSS sanitization and HTML escaping in UI client rendering engines.
"""

import re
from pathlib import Path


def test_app_js_escapes_product_queue_and_inputs():
    """Verify that ui/app.js escapes product names and IDs in innerHTML template literals."""
    app_js_path = Path("ui/app.js")
    assert app_js_path.exists(), "ui/app.js must exist"
    content = app_js_path.read_text(encoding="utf-8")

    # Verify escapeHtml helper is present
    assert "function escapeHtml" in content

    # Verify productQueueContainer innerHTML uses escapeHtml
    assert "escapeHtml(item.name" in content
    assert "escapeHtml(item.product_id)" in content


def test_studio_js_escapes_showcase_and_vault_items():
    """Verify that ui/studio.js escapes dynamic data in innerHTML template literals."""
    studio_js_path = Path("ui/studio.js")
    assert studio_js_path.exists(), "ui/studio.js must exist"
    content = studio_js_path.read_text(encoding="utf-8")

    # Verify escapeHtml helper is present
    assert "function escapeHtml" in content

    # Verify showcase pills use escapeHtml
    assert "escapeHtml(p.product_id)" in content
    assert "escapeHtml((p.name" in content

    # Verify vault items use escapeHtml
    assert "escapeHtml(fname)" in content
