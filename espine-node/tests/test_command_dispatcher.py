from unittest.mock import patch

from pytest import mark, raises

from espinenode.command_dispatcher import CommandDispatcher
from espinenode.handlers.base_handler import BaseHandler


class MockHandler(BaseHandler):
    def __init__(self):
        self.handled_commands = []
        self.should_raise     = False

    async def handle(self, command: dict):
        if self.should_raise:
            raise ValueError('Test error')

        self.handled_commands.append(command)

    async def stop(self):
        if self.should_raise:
            raise ValueError('Test error in stop')


def test_initialization_default_timeout():
    dispatcher = CommandDispatcher()

    assert isinstance(dispatcher, CommandDispatcher)
    assert dispatcher.timeout == 1000
    assert dispatcher.registry == {}
    assert dispatcher.is_active is True


def test_initialization_custom_timeout():
    dispatcher = CommandDispatcher(timeout=500)

    assert dispatcher.timeout == 500


def test_register_handler():
    dispatcher = CommandDispatcher()
    handler    = MockHandler()
    
    dispatcher.register('test_capability', handler)
    
    assert 'test_capability' in dispatcher.registry
    assert dispatcher.registry['test_capability'] == [handler]


def test_register_multiple_handlers():
    dispatcher = CommandDispatcher()
    handler1   = MockHandler()
    handler2   = MockHandler()
    
    dispatcher.register('capability1', handler1)
    dispatcher.register('capability2', handler2)
    
    assert len(dispatcher.registry) == 2
    assert dispatcher.registry['capability1'] == [handler1]
    assert dispatcher.registry['capability2'] == [handler2]


@patch('espinenode.command_dispatcher.ticks_ms')
@mark.asyncio
async def test_dispatch_registered_handler(mock_ticks_ms):
    mock_ticks_ms.return_value = 1000
    
    dispatcher = CommandDispatcher()
    handler    = MockHandler()

    dispatcher.register('test_command', handler)
    
    command = {
        'type'    : 'test_command',
        'payload' : 'value',
    }

    await dispatcher.dispatch(command)
    
    assert handler.handled_commands == ['value']
    assert dispatcher.is_active is True
    assert dispatcher.last_signal_time == 1000


@patch('espinenode.command_dispatcher.ticks_ms')
@patch('espinenode.command_dispatcher.log_debug')
@mark.asyncio
async def test_dispatch_unregistered_handler(mock_log_debug, mock_ticks_ms):
    mock_ticks_ms.return_value = 1000
    
    dispatcher = CommandDispatcher()
    command = {'type': 'unknown_command', 'data': 'value'}
    
    await dispatcher.dispatch(command)
    
    mock_log_debug.assert_called_with(
        'No handler registered for command type: unknown_command'
    )


@patch('espinenode.command_dispatcher.ticks_ms')
@patch('espinenode.command_dispatcher.log_error')
@mark.asyncio
async def test_dispatch_handler_exception(mock_log_error, mock_ticks_ms):
    """Test dispatching command when handler raises exception"""
    mock_ticks_ms.return_value = 1000
    
    dispatcher = CommandDispatcher()
    handler = MockHandler()
    handler.should_raise = True
    dispatcher.register('test_command', handler)
    
    command = {
        'type' : 'test_command',
        'data' : 'value',
    }

    await dispatcher.dispatch(command)
    
    # Verify error was logged
    assert mock_log_error.called


@patch('espinenode.command_dispatcher.ticks_ms')
@patch('espinenode.command_dispatcher.ticks_diff')
@patch('espinenode.command_dispatcher.sleep')
@patch('espinenode.command_dispatcher.log_debug')
@mark.asyncio
async def test_start_failsafe_triggered(mock_log_debug, mock_sleep, mock_ticks_diff, mock_ticks_ms):
    mock_ticks_ms.return_value  = 1000
    mock_ticks_diff.side_effect = [600, 0]
    mock_sleep.side_effect      = [None, Exception('Exit loop')]
    
    dispatcher = CommandDispatcher(timeout=500)
    handler    = MockHandler()

    dispatcher.register('test', handler)
    
    with raises(Exception, match='Exit loop'):
        await dispatcher.start()

    assert dispatcher.is_active is False
    mock_log_debug.assert_called_with('No signal received for 500 ms. Triggering failsafe.')


@patch('espinenode.command_dispatcher.log_error')
@mark.asyncio
async def test_failsafe_handler_exception(mock_log_error):
    dispatcher = CommandDispatcher()
    handler    = MockHandler()

    handler.should_raise = True

    dispatcher.register('test', handler)
    
    await dispatcher._failsafe()

    assert mock_log_error.called


@mark.asyncio
async def test_failsafe_multiple_handlers():
    dispatcher = CommandDispatcher()
    handler1   = MockHandler()
    handler2   = MockHandler()

    dispatcher.register('test1', handler1)
    dispatcher.register('test2', handler2)
    
    await dispatcher._failsafe()
