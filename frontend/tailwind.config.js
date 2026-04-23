/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef4ff',
          100: '#dbe7ff',
          500: '#4f6bff',
          600: '#3a52e6',
          700: '#2c3fb8',
        },
      },
    },
  },
  plugins: [],
};
