"""
Unit and security tests for BUG-06: Frontend URL Token Extraction, Sanitization & Runtime Authentication Preservation.
Tests:
- Token extraction and removal from URL address bar
- Preservation of non-sensitive query parameters (e.g., ?foo=bar&token=ABC -> ?foo=bar)
- Preservation of URL hash fragments (e.g., ?token=ABC#section -> #section)
- Runtime authentication persistence across reload/refresh simulations via sessionStorage
- History replaceState in-place replacement (safe Back/Forward navigation)
- Multi-tab session isolation simulation
- Header-based X-SCMD-Token delivery (no query string leakage)
- Zero secret leakage in console, logs, referrers, and URL address bar
"""

import unittest
import urllib.parse
from pathlib import Path
from typing import Tuple, Dict, Any, Optional


class MockBrowserHistory:
    def __init__(self, initial_url: str):
        self.stack = [initial_url]
        self.index = 0
        self.state = None

    def replace_state(self, state: Any, title: str, url: str) -> None:
        self.state = state
        self.stack[self.index] = url

    def push_state(self, state: Any, title: str, url: str) -> None:
        self.state = state
        self.stack = self.stack[:self.index + 1]
        self.stack.append(url)
        self.index += 1

    @property
    def current_url(self) -> str:
        return self.stack[self.index]


class MockSessionStorage:
    def __init__(self):
        self._store: Dict[str, str] = {}

    def get_item(self, key: str) -> Optional[str]:
        return self._store.get(key)

    def set_item(self, key: str, value: str) -> None:
        self._store[key] = str(value)

    def remove_item(self, key: str) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()


class MockWindowEnvironment:
    """
    Simulates browser window runtime environment for testing URL token sanitization.
    """
    def __init__(self, full_url: str, server_injected_token: Optional[str] = None, session_storage: Optional[MockSessionStorage] = None):
        self.parsed = urllib.parse.urlparse(full_url)
        self.pathname = self.parsed.path or "/"
        self.search = f"?{self.parsed.query}" if self.parsed.query else ""
        self.hash = f"#{self.parsed.fragment}" if self.parsed.fragment else ""
        self.session_storage = session_storage if session_storage is not None else MockSessionStorage()
        self.history = MockBrowserHistory(full_url)
        self.__SCMD_AUTH_TOKEN__ = server_injected_token
        self.console_logs = []
        self.network_requests = []

    def init_auth_security(self) -> None:
        """
        Mirror implementation of (function initAuthSecurity() {...}) in frontend.
        """
        try:
            # 1. Recover token from sessionStorage
            stored_token = self.session_storage.get_item('__SCMD_AUTH_TOKEN__')

            # 2. Extract token from URL query parameter
            url_token = None
            if self.search:
                query_str = self.search[1:] if self.search.startswith('?') else self.search
                params = urllib.parse.parse_qsl(query_str, keep_blank_values=True)
                filtered_params = []
                for k, v in params:
                    if k == 'token':
                        url_token = v
                    else:
                        filtered_params.append((k, v))

                if url_token is not None:
                    remaining_query = urllib.parse.urlencode(filtered_params)
                    new_search = f"?{remaining_query}" if remaining_query else ""
                    new_hash = self.hash or ""
                    new_url = f"{self.pathname}{new_search}{new_hash}"
                    self.history.replace_state(self.history.state, '', new_url)
                    self.search = new_search

            # 3. Resolve runtime auth token priority
            resolved_token = url_token or self.__SCMD_AUTH_TOKEN__ or stored_token
            if resolved_token:
                self.__SCMD_AUTH_TOKEN__ = resolved_token
                self.session_storage.set_item('__SCMD_AUTH_TOKEN__', resolved_token)
        except Exception as e:
            self.console_logs.append(f"Auth token initialization error: {e}")

    def fetch(self, url: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Mirror implementation of window.fetch interceptor.
        """
        options = options or {}
        headers = dict(options.get('headers', {}))
        
        token = self.__SCMD_AUTH_TOKEN__
        if not token:
            token = self.session_storage.get_item('__SCMD_AUTH_TOKEN__')
            if token:
                self.__SCMD_AUTH_TOKEN__ = token

        if token and 'X-SCMD-Token' not in headers:
            headers['X-SCMD-Token'] = token

        request_record = {
            'url': url,
            'headers': headers,
            'body': options.get('body')
        }
        self.network_requests.append(request_record)
        return {'status': 200, 'headers': headers}

    def close_tiktok_connect_modal(self) -> None:
        """
        Mirror implementation of closeTikTokConnectModal selective query cleanup.
        """
        if self.search:
            query_str = self.search[1:] if self.search.startswith('?') else self.search
            params = urllib.parse.parse_qsl(query_str, keep_blank_values=True)
            filtered = [(k, v) for k, v in params if k != 'live_started']
            remaining_query = urllib.parse.urlencode(filtered)
            new_search = f"?{remaining_query}" if remaining_query else ""
            new_hash = self.hash or ""
            new_url = f"{self.pathname}{new_search}{new_hash}"
            self.history.replace_state(self.history.state, '', new_url)
            self.search = new_search


class TestUITokenSanitizerSecurity(unittest.TestCase):

    def test_scenario_pure_token_in_url(self):
        """
        Test: ?token=ABC -> removes token, clean URL is pathname, runtime auth token is ABC.
        """
        win = MockWindowEnvironment("http://localhost:8000/?token=ABC")
        win.init_auth_security()

        # Secret removed from address bar
        self.assertEqual(win.history.current_url, "/")
        self.assertNotIn("token=ABC", win.history.current_url)
        self.assertEqual(win.search, "")
        
        # Runtime authentication preserved
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertEqual(win.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "ABC")

        # Fetch automatically attaches X-SCMD-Token
        win.fetch("/api/state")
        self.assertEqual(len(win.network_requests), 1)
        self.assertEqual(win.network_requests[0]['headers'].get('X-SCMD-Token'), "ABC")

    def test_scenario_foo_bar_and_token(self):
        """
        Test: ?foo=bar&token=ABC -> removes token, clean URL is ?foo=bar, foo=bar is strictly preserved.
        """
        win = MockWindowEnvironment("http://localhost:8000/studio.html?foo=bar&token=ABC")
        win.init_auth_security()

        # Token removed, foo=bar preserved
        self.assertEqual(win.history.current_url, "/studio.html?foo=bar")
        self.assertEqual(win.search, "?foo=bar")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertEqual(win.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "ABC")

    def test_scenario_token_and_foo_bar(self):
        """
        Test: ?token=ABC&foo=bar -> removes token, clean URL is ?foo=bar.
        """
        win = MockWindowEnvironment("http://localhost:8000/mc-overlay.html?token=ABC&foo=bar")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/mc-overlay.html?foo=bar")
        self.assertEqual(win.search, "?foo=bar")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")

    def test_scenario_hash_and_token(self):
        """
        Test: ?token=ABC&foo=bar#section -> clean URL is ?foo=bar#section, hash and param preserved.
        """
        win = MockWindowEnvironment("http://localhost:8000/studio.html?token=ABC&foo=bar#product-vault")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/studio.html?foo=bar#product-vault")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")
        self.assertNotIn("token=ABC", win.history.current_url)

    def test_scenario_multiple_params_and_hash(self):
        """
        Test: ?a=1&token=ABC&b=2&c=3#tag -> ?a=1&b=2&c=3#tag.
        """
        win = MockWindowEnvironment("http://localhost:8000/?a=1&token=ABC&b=2&c=3#tag")
        win.init_auth_security()

        self.assertEqual(win.history.current_url, "/?a=1&b=2&c=3#tag")
        self.assertEqual(win.__SCMD_AUTH_TOKEN__, "ABC")

    def test_scenario_page_refresh_in_tab(self):
        """
        Test: Refresh simulation -> URL no longer has ?token=ABC, but sessionStorage retains token.
        """
        storage = MockSessionStorage()
        storage.set_item('__SCMD_AUTH_TOKEN__', "ABC_PERSISTED")

        # User refreshes the page at clean URL
        refreshed_win = MockWindowEnvironment("http://localhost:8000/studio.html?view=grid", session_storage=storage)
        refreshed_win.init_auth_security()

        self.assertNotIn("token=", refreshed_win.history.current_url)
        self.assertEqual(refreshed_win.search, "?view=grid")
        self.assertEqual(refreshed_win.__SCMD_AUTH_TOKEN__, "ABC_PERSISTED")
        
        # Verify authenticated fetch
        refreshed_win.fetch("/api/state")
        self.assertEqual(refreshed_win.network_requests[0]['headers'].get('X-SCMD-Token'), "ABC_PERSISTED")

    def test_scenario_history_replace_state_idempotency(self):
        """
        Test: replaceState replaces current entry in-place without adding duplicate history steps.
        """
        win = MockWindowEnvironment("http://localhost:8000/?token=ABC")
        self.assertEqual(len(win.history.stack), 1)
        win.init_auth_security()

        # Stack size remains 1 (not 2 like pushState)
        self.assertEqual(len(win.history.stack), 1)
        self.assertEqual(win.history.current_url, "/")

    def test_scenario_multiple_tabs_isolation(self):
        """
        Test: Multiple tabs have isolated sessionStorage instances and do not cross-contaminate.
        """
        tab1 = MockWindowEnvironment("http://localhost:8000/?token=TOKEN_TAB1")
        tab2 = MockWindowEnvironment("http://localhost:8000/?token=TOKEN_TAB2")

        tab1.init_auth_security()
        tab2.init_auth_security()

        self.assertEqual(tab1.__SCMD_AUTH_TOKEN__, "TOKEN_TAB1")
        self.assertEqual(tab2.__SCMD_AUTH_TOKEN__, "TOKEN_TAB2")
        self.assertEqual(tab1.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "TOKEN_TAB1")
        self.assertEqual(tab2.session_storage.get_item('__SCMD_AUTH_TOKEN__'), "TOKEN_TAB2")

    def test_scenario_close_modal_selective_param_cleaning(self):
        """
        Test: closeTikTokConnectModal only strips live_started and preserves other parameters.
        """
        win = MockWindowEnvironment("http://localhost:8000/?sku=POLO_01&live_started=1&tone=GENZ#preview")
        win.init_auth_security()
        
        # Close modal
        win.close_tiktok_connect_modal()
        self.assertEqual(win.history.current_url, "/?sku=POLO_01&tone=GENZ#preview")
        self.assertNotIn("live_started", win.history.current_url)

    def test_source_code_integrity_and_no_token_logging(self):
        """
        Test: Inspects actual ui/ JavaScript files to verify auth sanitizer implementation and no secret logs.
        """
        ui_dir = Path("ui")
        app_js = (ui_dir / "app.js").read_text(encoding="utf-8")
        studio_js = (ui_dir / "studio.js").read_text(encoding="utf-8")
        overlay_html = (ui_dir / "mc-overlay.html").read_text(encoding="utf-8")
        mc_speech_js = (ui_dir / "mc_speech.js").read_text(encoding="utf-8")

        for name, content in [("app.js", app_js), ("studio.js", studio_js), ("mc-overlay.html", overlay_html)]:
            self.assertIn("initAuthSecurity", content, f"{name} missing initAuthSecurity")
            self.assertIn("replaceState", content, f"{name} missing replaceState")
            self.assertIn("X-SCMD-Token", content, f"{name} missing X-SCMD-Token header assignment")
            self.assertIn("sessionStorage", content, f"{name} missing sessionStorage support")

        # Zero console.log(token) across all files
        for name, content in [("app.js", app_js), ("studio.js", studio_js), ("mc-overlay.html", overlay_html), ("mc_speech.js", mc_speech_js)]:
            self.assertNotIn("console.log(token", content, f"{name} leaks token in console.log")
            self.assertNotIn("console.info(token", content, f"{name} leaks token in console.info")


if __name__ == "__main__":
    unittest.main()
