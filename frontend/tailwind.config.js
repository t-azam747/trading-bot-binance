/** @type {import('tailwindcss').Config} */
export default {
    content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['"JetBrains Mono"', '"Fira Code"', 'Consolas', 'monospace'],
            },
            colors: {
                surface: {
                    950: '#050810',
                    900: '#070b14',
                    800: '#0d1424',
                    700: '#131d30',
                    600: '#1a2540',
                },
                buy: {
                    DEFAULT: '#00d4a4',
                    dim: 'rgba(0,212,164,0.12)',
                    glow: 'rgba(0,212,164,0.3)',
                },
                sell: {
                    DEFAULT: '#ff4466',
                    dim: 'rgba(255,68,102,0.12)',
                    glow: 'rgba(255,68,102,0.3)',
                },
                brand: {
                    DEFAULT: '#4f77ff',
                    dim: 'rgba(79,119,255,0.12)',
                },
            },
            boxShadow: {
                buy: '0 0 24px rgba(0,212,164,0.25)',
                sell: '0 0 24px rgba(255,68,102,0.25)',
                card: '0 8px 32px rgba(0,0,0,0.5)',
            },
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4,0,0.6,1) infinite',
            },
        },
    },
    plugins: [],
}
