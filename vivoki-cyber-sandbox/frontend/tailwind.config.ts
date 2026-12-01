import type { Config } from 'tailwindcss';
const config: Config = { content: ['./src/**/*.{js,ts,jsx,tsx,mdx}'], theme: { extend: { colors: { ink:'#080d17',panel:'#111a29',line:'#26354a',cyan:'#5de1d0',muted:'#91a2b9' } } }, plugins: [] };
export default config;
