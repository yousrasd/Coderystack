/** @type {import('tailwindcss').Config} */
export default {
	content: ['./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}'],
	theme: {
		extend: {
			colors: {
				'primary-color': 'rgb(var(--color-primary) / <alpha-value>)',
				'primary-color-light': 'rgb(var(--color-primary-light) / <alpha-value>)',
				'secondary-color': 'rgb(var(--color-secondary) / <alpha-value>)',
				'secondary-color-light': 'rgb(var(--color-secondary-light) / <alpha-value>)',
				'bg-primary': '#fafcf9',
				'bg-primary-dark': '#101a19',
				'surface': '#ffffff',
				'surface-dark': '#162623',
				'surface-muted': '#e6f6ee',
				'surface-muted-dark': '#203632',
				'text-heading': '#0b2521',
				'text-heading-dark': '#f4fff9',
				'text-body': '#405b54',
				'text-body-dark': '#c0d7cd',
				'text-meta': '#59736b',
				'text-meta-dark': '#9dbcb2',
				'border-color': '#d7e6de',
				'border-color-dark': '#304640',
			},
			boxShadow: {
				'soft-line': '0 18px 45px rgba(11, 37, 33, 0.06)',
				'editorial': '0 28px 80px rgba(11, 37, 33, 0.16)',
			},
			screens: {
				'2xl': '1536px',
			}

		},
		fontFamily: {
			sans: ["Lato", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
			mono: ["IBM Plex Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
			poppins: ["Poppins", "sans-serif"],
		},

	},
	plugins: [],
	darkMode: 'selector',
}
