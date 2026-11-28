"""Read app-created asset metadata without sending any commands to a frame.

Run with Python 3; standard library only. Credentials and artwork stay in memory.
Only the printed summary is intended for sharing, never raw account responses.
"""
import asyncio
import getpass
import importlib
import io
import json
from pathlib import Path
import struct
import sys
import types
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[1]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Redirect refused')


def fetch(url, payload=None, headers=None, limit=8 * 1024 * 1024):
    parsed = urlparse(url)
    host = parsed.hostname or ''
    if parsed.scheme != 'https' or parsed.username or parsed.password or not (
        host.endswith('.switchbot.net') or host.endswith('.amazonaws.com')
        or host.endswith('.switch-bot.com')
    ):
        raise ValueError('Unexpected asset host; download skipped')
    request = Request(url, data=json.dumps(payload).encode() if payload is not None else None,
                      headers=headers or {})
    with build_opener(NoRedirect).open(request, timeout=35) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Response exceeds diagnostic size limit')
    return data


class Response:
    def __init__(self, url, payload, headers):
        self.url, self.payload, self.headers = url, payload, headers

    async def __aenter__(self):
        self.data = await asyncio.to_thread(fetch, self.url, self.payload, self.headers)
        self.status = 200
        return self

    async def __aexit__(self, *args):
        pass

    async def json(self):
        return json.loads(self.data)


class HTTP:
    def post(self, url, *, json, headers, timeout):
        return Response(url, json, headers)


def jpeg_size(data):
    """Read JPEG SOF dimensions without decoding or retaining the photograph."""
    stream = io.BytesIO(data)
    if stream.read(2) != b'\xff\xd8':
        return None
    while True:
        byte = stream.read(1)
        if not byte:
            return None
        if byte != b'\xff':
            continue
        marker = stream.read(1)
        while marker == b'\xff':
            marker = stream.read(1)
        if not marker or marker in (b'\xda', b'\xd9'):
            return None
        if marker[0] in (0x01, *range(0xd0, 0xd9)):
            continue
        length = stream.read(2)
        if len(length) != 2:
            return None
        length = int.from_bytes(length, 'big')
        if length < 2:
            return None
        block = stream.read(length - 2)
        if len(block) != length - 2:
            return None
        if marker[0] in (0xc0, 0xc1, 0xc2, 0xc3, 0xc5, 0xc6, 0xc7, 0xc9, 0xca, 0xcb, 0xcd, 0xce, 0xcf):
            if len(block) < 5:
                return None
            height, width = struct.unpack('>HH', block[1:5])
            return [width, height]


async def main():
    # Load cloud helpers without importing Home Assistant or its integration setup.
    package = types.ModuleType('_frame_profile')
    package.__path__ = [str(ROOT / 'custom_components/switchbot_frame_control')]
    sys.modules[package.__name__] = package
    onboarding = importlib.import_module('_frame_profile.onboarding')
    protocol = importlib.import_module('_frame_profile.protocol')
    print('Read-only profile check. No uploads, deletes, selections or Bluetooth commands.')
    username = input('SwitchBot app email: ').strip()
    password = getpass.getpass('SwitchBot app password (hidden): ')
    http = HTTP()
    account, frames = await onboarding.discover_account(http, username, password)
    frames = [frame for frame in frames if frame['model'] == 'frame2']
    if not frames:
        raise ValueError('No Frame 2 discovered')
    for number, frame in enumerate(frames, 1):
        print(f'{number}: {frame["name"]}')
    selected = int(input('Frame number [1]: ') or '1')
    if not 1 <= selected <= len(frames):
        raise ValueError('Invalid frame number')
    client = protocol.AppClient(http, onboarding.frame_seed(account, frames[selected - 1]))
    items = await client.catalogue()
    print('\nShare only the summary below:')
    print('Cloud picture count:', len(items))
    # Inspect at most three pictures; do not print IDs, titles or signed URLs.
    for number, item in enumerate(items[-3:], 1):
        result = {'picture': number, 'available_fields': sorted(item)}
        for field in ('mainImageUrl', 'ditheringImageUrl'):
            url = item.get(field)
            if not isinstance(url, str) or not url:
                continue
            try:
                data = await asyncio.to_thread(fetch, url)
                details = {'bytes': len(data)}
                if field == 'mainImageUrl':
                    details['jpeg_dimensions'] = jpeg_size(data)
                else:
                    details['nibble_values'] = sorted({n for b in data for n in (b >> 4, b & 15)})
                result[field] = details
            except Exception:
                result[field] = {'error': 'Asset could not be inspected; URL withheld'}
        print(json.dumps(result))
    print('Finished. No files saved and no frame commands sent.')


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nCancelled.')
    except Exception as error:
        # Network errors can contain signed URLs; never print exception messages.
        print(f'Profile check failed ({type(error).__name__}). No private response printed.')
        sys.exit(1)
