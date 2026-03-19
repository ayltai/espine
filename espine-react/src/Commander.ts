import type { DeviceLink, } from './DeviceLink';

export const createCommander = (link : DeviceLink, heartbeatInterval : number = 500) => {
    let lastSent : number = Date.now();

    const sendCommand = ({
        type,
        payload,
    } : {
        type     : string,
        payload? : Record<string, any>,
    }) => {
        link.send({
            type,
            payload,
        });

        lastSent = Date.now();
    };

    const heartbeat = setInterval(() => {
        if (Date.now() - lastSent > heartbeatInterval) {
            sendCommand({
                type : 'heartbeat',
            });
        }
    }, heartbeatInterval);

    return {
        sendCommand,
        dispose : () => {
            clearInterval(heartbeat);

            link.close();
        },
    };
};
