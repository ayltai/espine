from unittest.mock import MagicMock, patch

from pytest import raises

from espinenode.networks.wifi_manager import WiFiManager


def test_initialization_default_ip():
    wifi_manager = WiFiManager(ssid='test_ssid', password='test_password')

    assert wifi_manager.ssid == 'test_ssid'
    assert wifi_manager.password == 'test_password'
    assert wifi_manager.ip_address == '192.168.4.1'


def test_initialization_custom_ip():
    wifi_manager = WiFiManager(ssid='test_ssid', password='test_password', ip_address='192.168.1.100')

    assert wifi_manager.ssid == 'test_ssid'
    assert wifi_manager.password == 'test_password'
    assert wifi_manager.ip_address == '192.168.1.100'


@patch('espinenode.networks.wifi_manager.ENVIRONMENT', 'unix')
@patch('espinenode.networks.wifi_manager.log_debug')
def test_setup_unix_environment(mock_log_debug):
    wifi_manager = WiFiManager(ssid='test_ssid', password='test_password')
    wifi_manager.setup()
    
    mock_log_debug.assert_called_once_with('WiFi "test_ssid" simulated with IP address: 192.168.4.1')


@patch('espinenode.networks.wifi_manager.ENVIRONMENT', 'esp32')
@patch('espinenode.networks.wifi_manager.log_debug')
@patch('espinenode.networks.wifi_manager.sleep')
def test_setup_esp32_environment_success(mock_sleep, mock_log_debug):
    mock_wlan = MagicMock()
    mock_wlan.active.return_value = True
    
    with patch.dict('sys.modules', {'network': MagicMock(AP_IF=1, WLAN=lambda x: mock_wlan)}):
        wifi_manager = WiFiManager(ssid='test_ssid', password='test_password', ip_address='192.168.4.1')
        wifi_manager.setup()

        mock_wlan.connect.assert_called_once_with('test_ssid', 'test_password')


@patch('espinenode.networks.wifi_manager.ENVIRONMENT', 'esp32')
@patch('espinenode.networks.wifi_manager.WIFI_TIMEOUT', 2)
@patch('espinenode.networks.wifi_manager.sleep')
def test_setup_esp32_environment_timeout(mock_sleep):
    mock_wlan = MagicMock()
    mock_wlan.active.return_value = False
    
    with patch.dict('sys.modules', {
        'network': MagicMock(AP_IF=1, WLAN=lambda x: mock_wlan),
    }):
        wifi_manager = WiFiManager(ssid='test_ssid', password='test_password')
        
        with raises(RuntimeError, match='WiFiManager failed to initialise'):
            wifi_manager.setup()

        assert mock_sleep.call_count == 2
