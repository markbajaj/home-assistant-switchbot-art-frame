"""Manual selection timing diagnostic never registers or re-downloads artwork."""
import unittest
from unittest.mock import AsyncMock, Mock, patch
import asyncio
from test_controller import manager, FrameError
from test_fully_local import picture


class Tests(unittest.IsolatedAsyncioTestCase):
    def configured(self):
        m=manager();m.data['connection_mode']='wifi'
        m.data['last_cloud_delivery']={'index':91,'stage':'selection_accepted_unverified','started_at':1}
        m.client.catalogue=AsyncMock(return_value=[{'imageIndex':91}])
        m.client.download=AsyncMock();m.client.upload_assets=AsyncMock();m.client.register_image=AsyncMock()
        m.local_connection=AsyncMock(side_effect=AssertionError('No Bluetooth'))
        return m

    async def test_retry_only_selects_existing_cloud_picture(self):
        m=self.configured()
        await m.retry_last_cloud_selection()
        m.client.show.assert_awaited_once_with(91,'frame2')
        m.client.download.assert_not_awaited();m.client.upload_assets.assert_not_awaited()
        m.client.register_image.assert_not_awaited();m.local_connection.assert_not_awaited()
        self.assertFalse(m.last_storage_verified)
        self.assertEqual(m.data['last_cloud_delivery']['stage'],'selection_retry_accepted_unverified')
        self.assertEqual(m.data['last_cloud_delivery']['selection_retries'],1)

    async def test_missing_picture_does_not_select(self):
        m=self.configured();m.client.catalogue.return_value=[]
        with self.assertRaises(FrameError):await m.retry_last_cloud_selection()
        m.client.show.assert_not_awaited()

    async def test_wrong_mode_model_or_incomplete_submission_does_not_send(self):
        for mode,model,stage in [('local','frame2','selection_accepted_unverified'),
                                  ('wifi','frame1','selection_accepted_unverified'),
                                  ('wifi','frame2','download_requesting')]:
            m=self.configured();m.data['connection_mode']=mode;m.config['model']=model
            m.data['last_cloud_delivery']['stage']=stage
            with self.assertRaises(FrameError):await m.retry_last_cloud_selection()
            m.client.show.assert_not_awaited();m.client.catalogue.assert_not_awaited()

    async def test_failed_selection_records_uncertainty_without_retrying(self):
        m=self.configured();m.client.show.side_effect=TimeoutError()
        with self.assertRaises(FrameError):await m.retry_last_cloud_selection()
        self.assertEqual(m.client.show.await_count,1)
        self.assertEqual(m.data['last_cloud_delivery']['stage'],'selection_retry_failed')
        self.assertFalse(m.last_storage_verified)

    async def test_upload_records_stages_without_extra_commands(self):
        m=self.configured();m.cloud_art=AsyncMock(return_value=91)
        m.client.select_downloaded=AsyncMock(return_value=False)
        await m.deliver_cloud_art(picture())
        d=m.data['last_cloud_delivery']
        self.assertEqual(d['index'],91)
        self.assertEqual(d['stage'],'selection_accepted_unverified')
        self.assertLessEqual(d['started_at'],d['download_accepted_at'])
        self.assertLessEqual(d['download_accepted_at'],d['selection_requested_at'])
        m.client.download.assert_awaited_once_with(91,'frame2')
        m.client.select_downloaded.assert_awaited_once_with(91,'frame2')
        m.local_connection.assert_not_awaited()

    async def test_small_wifi_upload_schedules_one_retry_and_returns_immediately(self):
        m=self.configured();m.config['panel_size']='7.1'
        m.cloud_art=AsyncMock(return_value=91);m.client.select_downloaded=AsyncMock(return_value=False)
        m.queue_cloud_selection_retry=Mock()
        result=await m.deliver_cloud_art(picture())
        m.queue_cloud_selection_retry.assert_called_once_with(m.data['last_cloud_delivery'])
        self.assertEqual(result['cloud_delivery']['stage'],'selection_retry_scheduled')
        self.assertFalse(result['sent']);self.assertTrue(result['accepted'])
        m.client.show.assert_not_awaited()

    async def test_newer_send_cancels_old_selection_and_mode_change_skips(self):
        m=self.configured();old=dict(m.data['last_cloud_delivery'],stage='selection_retry_scheduled')
        await m.retry_last_cloud_selection(expected_delivery=old)
        m.client.show.assert_not_awaited()
        current=m.data['last_cloud_delivery'];current['stage']='selection_retry_scheduled'
        m.data['connection_mode']='local'
        await m.retry_last_cloud_selection(expected_delivery=current)
        self.assertEqual(current['stage'],'selection_retry_skipped')
        m.client.show.assert_not_awaited();m.client.catalogue.assert_not_awaited()

    async def test_notification_suppresses_scheduled_selection(self):
        m=self.configured();d=m.data['last_cloud_delivery'];d['stage']='selection_retry_scheduled'
        m.data['manual_baby']=True
        await m.retry_last_cloud_selection(expected_delivery=d)
        self.assertEqual(d['stage'],'selection_retry_skipped');m.client.show.assert_not_awaited()

    async def test_background_task_waits_once_and_is_cancelled_cleanly(self):
        m=self.configured();d=m.data['last_cloud_delivery'];d['stage']='selection_retry_scheduled'
        m.hass.async_create_task=asyncio.create_task
        sleep=AsyncMock()
        with patch('asyncio.sleep',sleep):
            m.queue_cloud_selection_retry(d)
            await asyncio.gather(*list(m.tasks))
        sleep.assert_awaited_once_with(60);m.client.show.assert_awaited_once_with(91,'frame2')
        self.assertEqual(d['selection_retries'],1)
        m.client.show.reset_mock();d['stage']='selection_retry_scheduled'
        m.queue_cloud_selection_retry(d)
        tasks=list(m.tasks)
        for task in tasks:task.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
        m.client.show.assert_not_awaited()
