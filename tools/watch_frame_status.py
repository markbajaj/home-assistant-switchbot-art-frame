"""SwitchBot status monitor with an explicit, single-upload test option."""
import argparse
from pathlib import Path
import shlex
import base64
import getpass
import hashlib
import hmac
import json
import time
import urllib.error
import urllib.request
import uuid
from urllib.parse import urlsplit
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upload', action='store_true', help='Prompt for one JPEG and send it once through the official API')
    args = parser.parse_args()
    jpeg = None
    if args.upload:
        entered = shlex.split(input('Drag a JPEG from Finder here, then press Return: '))
        if len(entered) != 1:
            raise ValueError('Choose exactly one JPEG file')
        path = Path(entered[0]).expanduser()
        if not path.is_file() or path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError('For this test choose a JPEG smaller than 4 MiB')
        jpeg = path.read_bytes()
        if not jpeg.startswith(b'\xff\xd8\xff'):
            raise ValueError('This test requires an actual JPEG file')
    token = getpass.getpass('SwitchBot token (hidden): ').strip()
    secret = getpass.getpass('SwitchBot secret (hidden): ').strip()
    if not token or not secret:
        raise ValueError('Both credentials are required')

    def read_api(path, payload=None):
        timestamp = str(int(time.time() * 1000))
        nonce = str(uuid.uuid4())
        signature = base64.b64encode(hmac.new(
            secret.encode(), (token + timestamp + nonce).encode(), hashlib.sha256
        ).digest()).decode()
        body = json.dumps(payload).encode() if payload is not None else None
        request = urllib.request.Request(
            'https://api.switch-bot.com/v1.1/' + path,
            headers={'Authorization': token, 'sign': signature,
                     't': timestamp, 'nonce': nonce, 'Content-Type': 'application/json'},
            data=body, method='POST' if payload is not None else 'GET')
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.load(response)
        if result.get('statusCode') != 100:
            raise ValueError('SwitchBot API status ' + str(result.get('statusCode')))
        return result.get('body', {})

    devices = read_api('devices').get('deviceList', [])
    frames = [device for device in devices
              if 'art frame' in device.get('deviceType', '').lower()]
    if not frames:
        print('No Art Frame returned by the official API. No commands sent.')
        print('Device types returned:', sorted({d.get('deviceType', 'unknown') for d in devices}))
        return
    for number, frame in enumerate(frames, 1):
        print(number, frame.get('deviceName', 'Frame'), frame.get('deviceType'))
    selection = int(input('Frame number: ')) if len(frames) > 1 else 1
    if not 1 <= selection <= len(frames):
        raise ValueError('Invalid frame number')
    device_id = frames[selection - 1]['deviceId']
    print('Polling every 10 seconds for up to 10 minutes. Ctrl+C stops.')
    if jpeg is None:
        print('Wait for the first status, then send one fresh photo from HA.')
    else:
        print('One official upload will follow the baseline. No selection retries will be sent.')
    print('Image path hashes exclude query signatures. Physical display timing still needs observation.')
    previous = None
    started = time.monotonic()
    while time.monotonic() - started < 600:
        try:
            status = read_api('devices/' + device_id + '/status')
            image = status.get('imageUrl')
            image_path = urlsplit(image).path if isinstance(image, str) and image else None
            fingerprint = hashlib.sha256(image_path.encode()).hexdigest()[:16] if image_path else None
            full_url_hash = hashlib.sha256(image.encode()).hexdigest()[:16] if image_path else None
            summary = {'image_path_hash': fingerprint, 'full_url_hash': full_url_hash, 'online': status.get('onlineStatus'),
                       'display_mode': status.get('displayMode'), 'battery': status.get('battery'),
                       'available_fields': sorted(status)}
            changed = previous is not None and fingerprint != previous
            print(datetime.now().astimezone().isoformat(timespec='seconds'),
                  'IMAGE CHANGED' if changed else 'status', json.dumps(summary), flush=True)
            previous = fingerprint
            if jpeg is not None:
                payload = {'commandType': 'command', 'command': 'uploadImage',
                           'parameter': {'imageBase64': 'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode()}}
                jpeg = None
                print(datetime.now().astimezone().isoformat(timespec='seconds'), 'Sending ONE uploadImage request', flush=True)
                try:
                    read_api('devices/' + device_id + '/commands', payload)
                except (urllib.error.URLError, TimeoutError, ValueError) as error:
                    label = ('HTTP ' + str(error.code)) if isinstance(error, urllib.error.HTTPError) else type(error).__name__
                    print('Upload response uncertain or rejected:', label,
                          'The upload will not be repeated. Watch the physical frame.', flush=True)
                else:
                    print('Upload accepted. Watch the physical frame and note the time it changes.', flush=True)
        except urllib.error.HTTPError as error:
            print('HTTP error', error.code, '(response body omitted)', flush=True)
            if error.code in (401, 403, 429):
                break
        except (urllib.error.URLError, TimeoutError):
            print('Network request failed; retrying next poll', flush=True)
        time.sleep(10)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped. No further requests will be sent.')
    except ValueError as error:
        print(error)
