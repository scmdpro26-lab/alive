import unittest
from typing import Dict, Any, Optional

class MockVideoUploadState:
    IDLE = 'IDLE'
    UPLOADING = 'UPLOADING'
    READY = 'READY'
    ERROR = 'ERROR'

class StudioVideoUploadManager:
    def __init__(self):
        self.videos: Dict[int, Dict[str, Any]] = {}
        self.launch_in_flight: bool = False

    def start_upload(self, segment_index: int, filename: str) -> None:
        self.videos[segment_index] = {
            'name': filename,
            'state': MockVideoUploadState.UPLOADING,
            'server_url': None,
            'error': None
        }

    def complete_upload_success(self, segment_index: int, server_url: str) -> None:
        if segment_index in self.videos:
            self.videos[segment_index]['state'] = MockVideoUploadState.READY
            self.videos[segment_index]['url'] = server_url
            self.videos[segment_index]['server_url'] = server_url
            self.videos[segment_index]['error'] = None

    def complete_upload_failure(self, segment_index: int, error_msg: str) -> None:
        if segment_index in self.videos:
            self.videos[segment_index]['state'] = MockVideoUploadState.ERROR
            self.videos[segment_index]['error'] = error_msg
            self.videos[segment_index]['server_url'] = None

    def can_launch(self) -> tuple[bool, str]:
        if self.launch_in_flight:
            return False, 'Launch already in flight (Double-click prevented)'
        
        for idx, item in self.videos.items():
            if item['state'] == MockVideoUploadState.UPLOADING:
                return False, f'Segment {idx} is still UPLOADING'
            if item['state'] == MockVideoUploadState.ERROR:
                return False, f'Segment {idx} is in ERROR ({item["error"]})'
            if item['state'] == MockVideoUploadState.READY and not item.get('server_url'):
                return False, f'Segment {idx} marked READY but missing server_url'
        return True, 'READY_TO_LAUNCH'

    def launch(self) -> bool:
        allowed, _ = self.can_launch()
        if not allowed:
            return False
        self.launch_in_flight = True
        return True


class TestStudioVideoUploadLifecycle(unittest.TestCase):
    def setUp(self):
        self.mgr = StudioVideoUploadManager()

    def test_single_video_upload_and_launch_block_until_ready(self):
        can_launch, _ = self.mgr.can_launch()
        self.true = self.assertTrue
        self.false = self.assertFalse
        self.assertTrue(can_launch)

        self.mgr.start_upload(1, 'intro_video.mp4')
        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('UPLOADING', reason)
        self.assertFalse(self.mgr.launch())

        self.mgr.complete_upload_success(1, '/api/vault/video/PROD_1/seg_1_intro.mp4')
        can_launch, _ = self.mgr.can_launch()
        self.assertTrue(can_launch)
        self.assertTrue(self.mgr.launch())

    def test_four_videos_and_partial_failure_retry_lifecycle(self):
        for i in range(1, 5):
            self.mgr.start_upload(i, f'video_{i}.mp4')

        self.mgr.complete_upload_success(1, '/api/vault/video/PROD_1/seg_1.mp4')
        self.mgr.complete_upload_success(2, '/api/vault/video/PROD_1/seg_2.mp4')
        self.mgr.complete_upload_failure(3, 'HTTP 504 Gateway Timeout')
        self.mgr.complete_upload_success(4, '/api/vault/video/PROD_1/seg_4.mp4')

        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('ERROR', reason)
        self.assertIn('Segment 3', reason)

        self.mgr.start_upload(3, 'video_3.mp4')
        self.assertFalse(self.mgr.can_launch()[0])

        self.mgr.complete_upload_success(3, '/api/vault/video/PROD_1/seg_3.mp4')
        can_launch, _ = self.mgr.can_launch()
        self.assertTrue(can_launch)
        self.assertTrue(self.mgr.launch())

    def test_idempotent_double_click_launch_prevention(self):
        self.mgr.start_upload(1, 'v1.mp4')
        self.mgr.complete_upload_success(1, '/api/vault/video/P1/v1.mp4')

        self.assertTrue(self.mgr.launch())
        can_launch, reason = self.mgr.can_launch()
        self.assertFalse(can_launch)
        self.assertIn('Double-click prevented', reason)
