export const createDeviceStore = <T>(initialState : T) => {
    let state = initialState;

    const listeners = new Set<(state : T) => void>();

    return {
        getState  : () => state,
        subscribe : (listener : (state : T) => void) => {
            listeners.add(listener);

            return () => listeners.delete(listener);
        },
        update    : (patch : Partial<T>) => {
            let hasChanged = false;

            for (const key in patch) {
                if (state[key] !== patch[key]) {
                    hasChanged = true;

                    break;
                }
            }

            if (hasChanged) {
                state = {
                    ...state,
                    ...patch,
                };

                listeners.forEach(listener => listener(state));
            }
        },
    };
};
