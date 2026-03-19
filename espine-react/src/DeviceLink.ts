export type DeviceLink = {
    send   : (data : Record<string, any>) => void,
    stream : (data : Uint8Array) => void,
    close  : () => void,
};

export const createDeviceLink = ({
    url,
    onStatus,
    onMessage,
    onStream,
    webSocket = new WebSocket(url),
} : {
    url        : string,
    onStatus   : (status : 'connected' | 'disconnected' | 'error', error? : Error) => void,
    onMessage  : (data : Record<string, any>) => void,
    onStream   : (data : Int16Array) => void,
    webSocket? : WebSocket,
}) : DeviceLink => {
    webSocket.binaryType = 'arraybuffer';

    webSocket.onopen  = () => onStatus('connected');
    webSocket.onerror = () => onStatus('error');

    webSocket.onclose = event => {
        onStatus('disconnected');

        if (event) console.warn(`WebSocket closed: code=${event.code}, reason=${event.reason}`);
    };

    webSocket.onmessage = event => {
        if (typeof event.data !== 'string') {
            try {
                onStream(new Int16Array(event.data));
            } catch (e) {
                onStatus('error', e as Error);
            }
        } else {
            try {
                onMessage(JSON.parse(event.data));
            } catch (e) {
                onStatus('error', e as Error);
            }
        }
    };

    return {
        send   : (data : Record<string, any>) => webSocket.readyState === WebSocket.OPEN && webSocket.send(JSON.stringify(data)),
        stream : (data : Uint8Array) => webSocket.readyState === WebSocket.OPEN && webSocket.send(data),
        close  : () => webSocket.close(),
    };
};
