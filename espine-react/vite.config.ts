/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react-swc';
import { resolve, } from 'path';
import { defineConfig, } from 'vite';

export default defineConfig({
    plugins : [
        react(),
    ],
    test    : {
        globals     : true,
        environment : 'jsdom',
        coverage    : {
            enabled    : true,
            provider   : 'v8',
            reporter   : [
                'json',
                'text',
            ],
            include    : [
                'src/**/*.ts',
            ],
            exclude    : [
                'src/**/vite-env.d.ts',
                'vite.config.ts',
                '.eslint.config.js',
            ],
            thresholds : {
                statements : 80,
            },
        },
        include     : [
            'src/**/*.test.ts',
        ],
        reporters   : [
            'default',
            'html',
        ],
    },
    build   : {
        sourcemap     : true,
        lib           : {
            entry    : resolve(__dirname, 'src/index.ts'),
            formats  : [
                'cjs',
                'es',
            ],
            name     : 'Espine-React',
            fileName : (format : string) => `index.${format}.js`,
        },
        rollupOptions : {
            external : [
                'react',
            ],
            output   : {
                globals : {
                    react : 'React',
                },
            },
        },
    },
});
