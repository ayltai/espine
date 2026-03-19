from sys import implementation

ENVIRONMENT   : str  = 'esp32' if implementation.name == 'micropython' else 'unix'
DEBUG_ENABLED : bool = True

SIGNAL_TIMEOUT  : int = 1000  # milliseconds
WIFI_TIMEOUT    : int = 20    # seconds
IP_ADDRESS      : str = '192.168.4.1'
SUBNET_MASK     : str = '255.255.255.0'
GATEWAY_ADDRESS : str = '192.168.4.1'

UNUSED_PINS : list[int] = []
