"""Test pacing and transport observations without changing packet semantics."""
import asyncio
import types
import unittest
from unittest.mock import AsyncMock, patch
from test_native_transfer import ble
from test_controller import manager, FrameError
from test_local_mode import Frame
from test_art_delivery import picture


def frame():
    f=object.__new__(ble.LocalFrame)
    f.client=types.SimpleNamespace(services=types.SimpleNamespace(
        get_characteristic=lambda _:types.SimpleNamespace(max_write_without_response_size=244)),
        write_gatt_char=AsyncMock())
    return f


class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_pacing_and_packet_cap_apply_without_changing_bytes(self):
        f=frame();f.q=asyncio.Queue();f.q.put_nowait(b'\x01')
        f.transfer_options={'packet_delay_ms':10,'max_packet_size':100}
        self.assertEqual(await f.transfer_size(),100)
        with patch('asyncio.sleep',AsyncMock()) as sleep:
            await f.raw(b'x'*250)
        self.assertEqual([call.args[1] for call in f.client.write_gatt_char.await_args_list],
                         [b'x'*100,b'x'*100,b'x'*50])
        self.assertEqual(sleep.await_count,3)
        self.assertTrue(all(call.args==(0.01,) for call in sleep.await_args_list))

    async def test_progress_advances_only_after_ack_and_rejection_remains_visible(self):
        f=frame();f.raw=AsyncMock(side_effect=[b'\x01',b'\x01',*[bytes.fromhex('0200000005')]*3])
        progress=[]
        with patch('asyncio.sleep',AsyncMock()):
            with self.assertRaisesRegex(RuntimeError,'data failed at 8192/960000'):
                await f.upload_native(7,b'\x11'*960000,lambda sent,total,size:progress.append(sent))
        self.assertEqual(progress,[0,8192])
        self.assertEqual(f.transfer_trace['acknowledged_bytes'],8192)
        self.assertEqual(f.transfer_trace['last_reply']['reply_prefix'],'0200000005')
        self.assertEqual(f.transfer_trace['last_reply']['offset'],8192)
        self.assertEqual(f.transfer_trace['block_retries'],2)
        self.assertEqual(f._transfer_ack_timeout,20)

    async def test_block_pacing_preserves_blocks_finish_crc_and_bounded_trace(self):
        f=frame();f.raw=AsyncMock(return_value=b'\x01')
        f.transfer_options={'block_delay_ms':20};progress=[]
        with patch('asyncio.sleep',AsyncMock()) as sleep:
            await f.upload_native(7,b'\x11'*960000,lambda sent,total,size:progress.append(sent))
        self.assertEqual(sleep.await_count,117)
        self.assertTrue(all(call.args==(0.02,) for call in sleep.await_args_list))
        blocks=[call.args[0] for call in f.raw.await_args_list if call.args[0][7]==1]
        self.assertEqual(len(blocks),118)
        self.assertEqual(b''.join(packet[18:-2] for packet in blocks),b'\x11'*960000)
        self.assertEqual(f.raw.await_args_list[-1].args[0][7],2)
        self.assertEqual(progress[-1],960000)
        self.assertEqual(f.transfer_trace['status'],'transferred')
        self.assertEqual(len(f.transfer_trace['recent_replies']),8)
        self.assertNotIn('data',f.transfer_trace)

    async def test_options_persist_per_frame_without_mode_or_cloud_changes(self):
        m=manager();other=manager();m.data['connection_mode']='wifi'
        await m.set_bluetooth_transfer_options({'packet_delay_ms':10,'attempts':1,'timeout_seconds':300})
        self.assertEqual(m.connection_mode(),'wifi')
        self.assertEqual(m.bluetooth_transfer_options()['attempts'],1)
        self.assertEqual(other.bluetooth_transfer_options()['packet_delay_ms'],1)
        self.assertEqual(m.store.saved[-1]['bluetooth_transfer_options']['timeout_seconds'],300)
        m.client.show.assert_not_awaited()

    async def test_invalid_busy_and_original_frame_options_are_rejected(self):
        m=manager()
        for options in ({'packet_delay_ms':-1},{'attempts':4},{'attempts':True},
                        {'max_packet_size':245},{'timeout_seconds':901},{'unknown':1},{}):
            with self.assertRaises(FrameError):await m.set_bluetooth_transfer_options(options)
        async with m.lock:
            with self.assertRaises(FrameError):await m.set_bluetooth_transfer_options({'attempts':1})
        m.config['model']='frame1'
        with self.assertRaises(FrameError):await m.set_bluetooth_transfer_options({'attempts':1})

    async def test_single_attempt_keeps_detail_and_never_selects_after_failure(self):
        m=manager();m.data['bluetooth_transfer_options']={'attempts':1,'timeout_seconds':300}
        f=Frame([7],'01000700');f.upload_native=AsyncMock(side_effect=RuntimeError(
            'Bluetooth image transfer data failed at 81920/960000 bytes; packet size 244; RuntimeError: Frame rejected Bluetooth image block: 0200000005'))
        f.transfer_trace={'last_reply':{'reply_prefix':'0200000005','offset':81920},'acknowledged_bytes':81920}
        m.local_connection=AsyncMock(return_value=f)
        with self.assertRaisesRegex(FrameError,'after 1 attempts'):
            await m.ensure_local_art(7,picture())
        self.assertEqual(f.upload_native.await_count,1);f.show.assert_not_awaited()
        snapshot=m.data['last_transfer']
        self.assertEqual(snapshot['trace']['last_reply']['offset'],81920)
        self.assertIn('0200000005',snapshot['failures'][0]['detail'])
        self.assertEqual(m.last_transport,'Bluetooth')
