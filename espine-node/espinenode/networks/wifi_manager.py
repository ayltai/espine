from time import sleep

from espinenode.configs import ENVIRONMENT, GATEWAY_ADDRESS, IP_ADDRESS, SUBNET_MASK, WIFI_TIMEOUT
from espinenode.utils.logging import log_debug


class WiFiManager:
    def __init__(self, ssid: str, password: str, ap_mode: int = 0, ip_address: str = IP_ADDRESS):
        self.ssid       = ssid
        self.password   = password
        self.ip_address = ip_address
        self.ap_mode    = ap_mode

    def setup(self) -> None:
        if ENVIRONMENT == 'esp32':
            # pylint: disable=import-error,import-outside-toplevel
            from network import AP_IF, STA_IF, WLAN

            wlan = WLAN(AP_IF if self.ap_mode == 1 else STA_IF)
            wlan.active(True)

            if self.ap_mode == 1:
                wlan.ifconfig((self.ip_address, SUBNET_MASK, GATEWAY_ADDRESS, self.ip_address))
                wlan.config(ssid=self.ssid, key=self.password)
            else:
                wlan.ifconfig((self.ip_address, SUBNET_MASK, GATEWAY_ADDRESS, GATEWAY_ADDRESS))
                wlan.connect(self.ssid, self.password)

            timeout: int = WIFI_TIMEOUT
            while not wlan.active() and timeout > 0:
                sleep(1)

                timeout -= 1

            if timeout == 0:
                raise RuntimeError('WiFiManager failed to initialise')

            log_debug(f'WiFi "{self.ssid}" started with IP address: {self.ip_address if self.ap_mode == 1 else wlan.ifconfig()[0]}')
        else:
            log_debug(f'WiFi "{self.ssid}" simulated with IP address: {self.ip_address}')
