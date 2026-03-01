/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        mining: {
          primary: '#1e3a8a',
          secondary: '#059669',
          accent: '#f59e0b',
          danger: '#dc2626',
        }
      }
    },
  },
  plugins: [],
}
