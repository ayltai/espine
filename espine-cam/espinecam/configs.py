from sys import implementation

ENVIRONMENT   : str  = 'esp32' if implementation.name == 'micropython' else 'unix'
DEBUG_ENABLED : bool = True

WIFI_TIMEOUT    : int = 20    # seconds
IP_ADDRESS      : str = '192.168.4.2'
SUBNET_MASK     : str = '255.255.255.0'
GATEWAY_ADDRESS : str = '192.168.4.1'
