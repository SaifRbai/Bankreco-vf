/** @type {import('tailwindcss').Config} */
// ============================================================
// THEME ORIGINAL — avant le rebrand BH Bank Tunisia
// Pour restaurer : copier ce fichier vers ../tailwind.config.js
// ============================================================
export default {
  content: ['./src/**/*.{tsx,ts,jsx,js}', './index.html'],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'sans-serif'],
        display: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        // BH Bank red — institutional crimson
        primary: {
          50:  '#FEF2F3',
          100: '#FCE4E6',
          200: '#F8C5C9',
          300: '#F19298',
          400: '#E55A63',
          500: '#D62828',
          DEFAULT: '#C8102E',
          600: '#B30E28',
          dark: '#8B0015',
          700: '#8B0015',
          800: '#6B0010',
          900: '#42000A',
        },
        // BH Bank deep navy
        'deep-blue': {
          50:  '#F1F4F9',
          100: '#DDE4EE',
          200: '#B6C3D6',
          300: '#7E92B1',
          400: '#4D6789',
          DEFAULT: '#1E3A5F',
          500: '#1E3A5F',
          600: '#172E4B',
          700: '#102137',
          dark: '#0B1726',
          800: '#0B1726',
          900: '#070F1A',
        },
        // Subtle gold accent — used very sparingly (highlights only)
        gold: {
          DEFAULT: '#C9A24B',
          light: '#E8D7A3',
          dark: '#8C6E22',
        },
        surface: {
          DEFAULT: '#F7F8FB',
          alt: '#EEF1F6',
          soft: '#FBFBFD',
        },
        'modern-gray': '#E5E7EB',
        'elegant-black': '#0B1220',
      },
      boxShadow: {
        'glow-red': '0 0 0 4px rgba(200, 16, 46, 0.18), 0 10px 30px -5px rgba(200, 16, 46, 0.45)',
        'glow-blue': '0 0 0 4px rgba(30, 58, 95, 0.18), 0 10px 30px -5px rgba(30, 58, 95, 0.45)',
        'glow-gold': '0 0 30px rgba(201, 162, 75, 0.30)',
        premium: '0 30px 60px -20px rgba(30, 58, 95, 0.20), 0 8px 20px -10px rgba(30, 58, 95, 0.12)',
        'soft-lift': '0 1px 2px rgba(11, 18, 32, 0.04), 0 4px 12px rgba(11, 18, 32, 0.06)',
        'card-hover': '0 20px 40px -16px rgba(30, 58, 95, 0.18)',
        'inner-soft': 'inset 0 1px 2px rgba(11, 18, 32, 0.06)',
      },
      backgroundImage: {
        'gradient-primary': 'linear-gradient(135deg, #C8102E 0%, #8B0015 100%)',
        'gradient-deep': 'linear-gradient(135deg, #1E3A5F 0%, #0B1726 100%)',
        'gradient-premium': 'linear-gradient(135deg, #1E3A5F 0%, #102137 50%, #C8102E 100%)',
        'gradient-hero': 'radial-gradient(1200px 600px at 0% 0%, rgba(200,16,46,0.10), transparent 60%), radial-gradient(900px 500px at 100% 100%, rgba(30,58,95,0.10), transparent 60%)',
        'shine': 'linear-gradient(110deg, transparent 30%, rgba(255,255,255,0.45) 50%, transparent 70%)',
        'mesh-blue': 'radial-gradient(circle at 20% 20%, rgba(200,16,46,0.18), transparent 40%), radial-gradient(circle at 80% 80%, rgba(201,162,75,0.18), transparent 45%), linear-gradient(135deg, #1E3A5F 0%, #0B1726 100%)',
      },
      borderRadius: {
        '4xl': '2rem',
      },
      animation: {
        shimmer: 'shimmer 2.4s linear infinite',
        float: 'float 6s ease-in-out infinite',
        'float-slow': 'float 9s ease-in-out infinite',
        'pulse-glow': 'pulse-glow 2.4s ease-in-out infinite',
        'fade-up': 'fade-up 0.55s ease-out both',
        'fade-in': 'fade-in 0.4s ease-out both',
        'slide-in-right': 'slide-in-right 0.5s cubic-bezier(0.22,1,0.36,1) both',
        'gradient-x': 'gradient-x 8s ease infinite',
        'spin-slow': 'spin 16s linear infinite',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-12px)' },
        },
        'pulse-glow': {
          '0%, 100%': { boxShadow: '0 0 0 0 rgba(200,16,46,0.45)' },
          '50%': { boxShadow: '0 0 0 14px rgba(200,16,46,0)' },
        },
        'fade-up': {
          '0%': { opacity: 0, transform: 'translateY(16px)' },
          '100%': { opacity: 1, transform: 'translateY(0)' },
        },
        'fade-in': {
          '0%': { opacity: 0 },
          '100%': { opacity: 1 },
        },
        'slide-in-right': {
          '0%': { opacity: 0, transform: 'translateX(24px)' },
          '100%': { opacity: 1, transform: 'translateX(0)' },
        },
        'gradient-x': {
          '0%, 100%': { backgroundPosition: '0% 50%' },
          '50%': { backgroundPosition: '100% 50%' },
        },
      },
      transitionTimingFunction: {
        'out-expo': 'cubic-bezier(0.16, 1, 0.3, 1)',
        spring: 'cubic-bezier(0.22, 1, 0.36, 1)',
      },
    },
  },
  plugins: [],
}
