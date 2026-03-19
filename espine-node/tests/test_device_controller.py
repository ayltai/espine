from unittest.mock import AsyncMock, MagicMock, patch, call

from pytest import mark

from espinenode.device_controller import DeviceController
from espinenode.command_dispatcher import CommandDispatcher


def test_initialization():
    dispatcher        = CommandDispatcher()
    device_controller = DeviceController(dispatcher)
    
    assert isinstance(device_controller, DeviceController)
    assert device_controller.dispatcher == dispatcher
    assert device_controller.app is not None


@patch('espinenode.device_controller.log_debug')
@mark.asyncio
async def test_start_server(mock_log_debug):
    dispatcher        = CommandDispatcher()
    device_controller = DeviceController(dispatcher)

    device_controller.app.start_server = AsyncMock()
    
    await device_controller.start(host='192.168.1.1', port=8080)
    
    mock_log_debug.assert_called_with('Starting DeviceController on 192.168.1.1:8080')
    device_controller.app.start_server.assert_called_once_with(host='192.168.1.1', port=8080)


@patch('espinenode.device_controller.log_debug')
@mark.asyncio
async def test_start_server_default_params(mock_log_debug):
    dispatcher        = CommandDispatcher()
    device_controller = DeviceController(dispatcher)

    device_controller.app.start_server = AsyncMock()
    
    await device_controller.start()
    
    mock_log_debug.assert_called_with('Starting DeviceController on 0.0.0.0:80')
    device_controller.app.start_server.assert_called_once_with(host='0.0.0.0', port=80)
