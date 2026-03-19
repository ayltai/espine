from asyncio import sleep_ms
from time import ticks_diff, ticks_ms

import camera

from microdot import Microdot, Response

from espinecam.configs import ENVIRONMENT
from espinecam.utils.logging import log_debug, log_error

TARGET_FPS : int = 5

FRAME_SIZES : dict[str, int] = {
    '96x96'     : camera.FRAME_96X96,
    '160x120'   : camera.FRAME_QQVGA,
    '176x144'   : camera.FRAME_QCIF,
    '240x176'   : camera.FRAME_HQVGA,
    '240x240'   : camera.FRAME_240X240,
    '320x240'   : camera.FRAME_QVGA,
    '400x296'   : camera.FRAME_CIF,
    '480x320'   : camera.FRAME_QVGA,
    '640x480'   : camera.FRAME_VGA,
    '800x600'   : camera.FRAME_SVGA,
    '1024x768'  : camera.FRAME_XGA,
    '1280x720'  : camera.FRAME_HD,
    '1280x1024' : camera.FRAME_SXGA,
    '1600x1200' : camera.FRAME_UXGA,
    '1920x1080' : camera.FRAME_FHD,
    '720x1280'  : camera.FRAME_P_HD,
    '1536x2048' : camera.FRAME_P_3MP,
    '2048x1536' : camera.FRAME_QXGA,
    '2560x1440' : camera.FRAME_QHD,
    '2560x1600' : camera.FRAME_WQXGA,
    '1080x1920' : camera.FRAME_P_FHD,
    '2560x2048' : camera.FRAME_QSXGA,
}


class DeviceController:
    def __init__(self):
        self.app = Microdot()

        try:
            camera.init(0, format=camera.JPEG, fb_location=camera.PSRAM)
        # pylint: disable=broad-except
        except Exception as e:
            log_error(e)

        self._setup_routes()

    @staticmethod
    def _stream_frames(frame_rate: int = TARGET_FPS):
        boundary     : bytes = b'--frame\r\n'
        content_type : bytes = b'Content-Type: image/jpeg\r\n'

        last_frame_time   : int = ticks_ms()
        frame_interval_ms : int = 1000 // frame_rate

        while True:
            current_time = ticks_ms()
            elapsed_time = ticks_diff(current_time, last_frame_time)

            if elapsed_time >= frame_interval_ms:
                buffer = camera.capture()
                if buffer:
                    last_frame_time = current_time

                    yield boundary
                    yield content_type
                    yield b'Content-Length: ' + str(len(buffer)).encode() + b'\r\n\r\n'
                    yield buffer
                    yield b'\r\n'

            sleep_ms(10)

    def _setup_routes(self) -> None:
        @self.app.route('/health')
        async def health(request):
            return {
                'status'      : 'ok',
                'environment' : ENVIRONMENT,
            }, 200

        @self.app.route('/video/<frame_size>')
        async def video(request, frame_size: str = '640x480'):
            try:
                camera.framesize(FRAME_SIZES[frame_size] if frame_size in FRAME_SIZES else camera.FRAME_VGA)
                camera.quality(request.args.get('quality', 15, int))

                return Response(body=self._stream_frames(request.args.get('frame_rate', TARGET_FPS, int)), headers={
                    'Content-Type'  : 'multipart/x-mixed-replace; boundary=frame',
                    'Cache-Control' : 'no-cache',
                    'Pragma'        : 'no-cache',
                })
            # pylint: disable=broad-except
            except Exception as e:
                log_error(e)

    async def start(self, host: str = '0.0.0.0', port: int = 80) -> None:
        log_debug(f'Starting DeviceController on {host}:{port}')

        await self.app.start_server(host=host, port=port)
