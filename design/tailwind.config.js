/**
 * Meridian Advisor Console — Tailwind config
 * Tokens are sourced from design-tokens/tokens.css (single source of truth).
 * Import that CSS once in your app entry so the var() references resolve:
 *
 *   import './design-tokens/tokens.css';
 *
 * Tailwind v3. For v4, the same values can live in an @theme block instead.
 *
 * @type {import('tailwindcss').Config}
 */
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx,html}'],
  theme: {
    extend: {
      colors: {
        // Surfaces
        bg: 'var(--color-bg)',
        surface: {
          DEFAULT: 'var(--color-surface)',
          subtle: 'var(--color-surface-subtle)',
          inset: 'var(--color-surface-inset)',
        },

        // Borders (use via border-border, border-border-subtle, …)
        border: {
          DEFAULT: 'var(--color-border)',
          subtle: 'var(--color-border-subtle)',
          field: 'var(--color-border-field)',
          strong: 'var(--color-border-strong)',
        },

        // Text — text-ink, text-ink-secondary, …
        ink: {
          DEFAULT: 'var(--text-primary)',
          secondary: 'var(--text-secondary)',
          tertiary: 'var(--text-tertiary)',
          muted: 'var(--text-muted)',
          'on-dark': 'var(--text-on-dark)',
          'on-accent': 'var(--text-on-accent)',
        },

        // Brand / accent
        brand: {
          50: 'var(--amber-50)',
          100: 'var(--amber-100)',
          200: 'var(--amber-200)',
          300: 'var(--amber-300)',
          400: 'var(--amber-400)',
          500: 'var(--amber-500)',
          600: 'var(--amber-600)',
          700: 'var(--amber-700)',
        },
        accent: {
          DEFAULT: 'var(--accent)',
          hover: 'var(--accent-hover)',
          soft: 'var(--accent-soft)',
          link: 'var(--accent-link)',
        },

        // Dark chrome
        navy: {
          600: 'var(--navy-600)',
          700: 'var(--navy-700)',
          800: 'var(--navy-800)',
          850: 'var(--navy-850)',
          900: 'var(--navy-900)',
        },

        // Status — bg-status-active / text-status-active-text / …
        status: {
          'active': 'var(--status-active-surface)',
          'active-text': 'var(--status-active-text)',
          'active-dot': 'var(--status-active-dot)',
          'inactive': 'var(--status-inactive-surface)',
          'inactive-text': 'var(--status-inactive-text)',
          'inactive-dot': 'var(--status-inactive-dot)',
          'archived': 'var(--status-archived-surface)',
          'archived-text': 'var(--status-archived-text)',
          'archived-dot': 'var(--status-archived-dot)',
        },

        // Specialty chips
        spec: {
          'wealth': 'var(--spec-wealth-surface)',
          'wealth-text': 'var(--spec-wealth-text)',
          'tax': 'var(--spec-tax-surface)',
          'tax-text': 'var(--spec-tax-text)',
          'estate': 'var(--spec-estate-surface)',
          'estate-text': 'var(--spec-estate-text)',
          'insurance': 'var(--spec-insurance-surface)',
          'insurance-text': 'var(--spec-insurance-text)',
          'retirement': 'var(--spec-retirement-surface)',
          'retirement-text': 'var(--spec-retirement-text)',
        },
      },

      fontFamily: {
        sans: 'var(--font-sans)',
      },

      // Bespoke scale used by this UI (denser than Tailwind defaults).
      fontSize: {
        '2xs': 'var(--text-2xs)',
        xs: 'var(--text-xs)',
        sm: 'var(--text-sm)',
        base: 'var(--text-base)',
        md: 'var(--text-md)',
        lg: 'var(--text-lg)',
        xl: 'var(--text-xl)',
        '2xl': 'var(--text-2xl)',
        '3xl': 'var(--text-3xl)',
        '4xl': 'var(--text-4xl)',
      },

      fontWeight: {
        normal: 'var(--weight-normal)',
        medium: 'var(--weight-medium)',
        book: 'var(--weight-book)',
        semibold: 'var(--weight-semibold)',
        bold: 'var(--weight-bold)',
        heavy: 'var(--weight-heavy)',
      },

      letterSpacing: {
        tight: 'var(--tracking-tight)',
        snug: 'var(--tracking-snug)',
        wide: 'var(--tracking-wide)',
      },

      borderRadius: {
        sm: 'var(--radius-sm)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        xl: 'var(--radius-xl)',
        '2xl': 'var(--radius-2xl)',
        full: 'var(--radius-full)',
      },

      boxShadow: {
        xs: 'var(--shadow-xs)',
        card: 'var(--shadow-card)',
        hover: 'var(--shadow-hover)',
        button: 'var(--shadow-button)',
        panel: 'var(--shadow-panel)',
        modal: 'var(--shadow-modal)',
      },

      ringColor: {
        DEFAULT: 'var(--focus-ring)',
      },

      maxWidth: {
        content: 'var(--content-max)',
      },

      width: {
        sidebar: 'var(--sidebar-width)',
        slideover: 'var(--slideover-width)',
        panel: 'var(--panel-width)',
      },

      backgroundImage: {
        sidebar: 'linear-gradient(180deg, var(--sidebar-bg-from) 0%, var(--sidebar-bg-to) 100%)',
      },
    },
  },
  plugins: [],
};