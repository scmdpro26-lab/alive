"""
Unit tests for TikTokShopScraper (SSR parser & real image URL extraction).
"""

import unittest
from autolive.integrations.tiktok.tiktok_scraper import TikTokShopScraper


class TestTikTokShopScraper(unittest.TestCase):

    def test_extract_product_id(self):
        url1 = "https://shop.tiktok.com/view/product/1729482910482019"
        self.assertEqual(TikTokShopScraper.extract_product_id(url1), "1729482910482019")

        url2 = "https://shop.tiktok.com/item?productId=SKU_POLO_99"
        self.assertEqual(TikTokShopScraper.extract_product_id(url2), "SKU_POLO_99")

        url3 = "@scmd_pro"
        self.assertIsNone(TikTokShopScraper.extract_product_id(url3))

    def test_parse_ssr_html_rehydration(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head><title>TikTok Shop</title></head>
        <body>
            <script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">
            {
                "__DEFAULT_SCOPE__": {
                    "product": {
                        "product_id": "SKU_REAL_123",
                        "title": "Áo Polo Nam Cao Cấp Thật 100%",
                        "price": 149000,
                        "original_price": 299000,
                        "stock": 350,
                        "category_name": "Thời Trang Nam",
                        "description": "Vải cotton cá sấu 100% thoáng mát",
                        "main_images": [
                            "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_1.jpg",
                            "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_2.jpg"
                        ]
                    }
                }
            }
            </script>
        </body>
        </html>
        """
        data = TikTokShopScraper.parse_ssr_html(sample_html)
        self.assertIsNotNone(data)

        extracted = TikTokShopScraper._extract_details_from_rehydration(data, "https://shop.tiktok.com/view/product/SKU_REAL_123")
        self.assertEqual(extracted["product_id"], "SKU_REAL_123")
        self.assertEqual(extracted["name"], "Áo Polo Nam Cao Cấp Thật 100%")
        self.assertEqual(extracted["price_vnd"], 149000.0)
        self.assertEqual(extracted["base_price_vnd"], 299000.0)
        self.assertEqual(extracted["discount_percent"], 50)
        self.assertEqual(extracted["thumbnail_url"], "https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_1.jpg")
        self.assertIn("https://p16-oec-va.ibyteimg.com/tos-maliva-i-o3syd03w52-us/polo_hd_2.jpg", extracted["gallery_urls"])

    def test_extract_og_meta_tags(self):
        sample_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta property="og:title" content="Dép Kẹp Nam Nữ Siêu Êm" />
            <meta property="og:image" content="https://p16-oec-va.ibyteimg.com/tos-maliva/dep_main.jpg" />
            <meta property="og:description" content="Đế cao su nguyên khối chống trượt" />
        </head>
        <body>
            <img src="https://p16-oec-va.ibyteimg.com/tos-maliva/dep_gallery_1.jpg" />
        </body>
        </html>
        """
        res = TikTokShopScraper._extract_og_meta_tags(sample_html, "https://shop.tiktok.com/view/product/SKU_DEP_999")
        self.assertEqual(res["product_id"], "SKU_DEP_999")
        self.assertEqual(res["name"], "Dép Kẹp Nam Nữ Siêu Êm")
        self.assertEqual(res["thumbnail_url"], "https://p16-oec-va.ibyteimg.com/tos-maliva/dep_main.jpg")
        self.assertIn("https://p16-oec-va.ibyteimg.com/tos-maliva/dep_gallery_1.jpg", res["gallery_urls"])

    def test_is_safe_tiktok_url_ssrf_blocking(self):
        # Whitelisted TikTok URLs
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://shop.tiktok.com/view/product/12345"))
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://vt.tiktok.com/ZSjabc/"))
        self.assertTrue(TikTokShopScraper.is_safe_tiktok_url("https://seller-vn.tiktok.com/product/123"))

        # Blocked SSRF Attacker URLs
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://127.0.0.1:8000/api/secret"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://169.254.169.254/latest/meta-data/"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("https://evil-attacker.com/tiktok.com"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("file:///etc/passwd"))
        self.assertFalse(TikTokShopScraper.is_safe_tiktok_url("http://localhost:4455"))

    def test_fetch_product_async_ssrf_rejected(self):
        import asyncio
        res = asyncio.run(TikTokShopScraper.fetch_product_from_url_async("http://127.0.0.1:8000/internal_admin"))
        self.assertIsNone(res)


if __name__ == "__main__":
    unittest.main()
