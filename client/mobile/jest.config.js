/** @type {import('jest').Config} */
module.exports = {
  clearMocks: true,
  collectCoverageFrom: [
    'api/**/*.{ts,tsx}',
    'app/**/*.{ts,tsx}',
    'auth/**/*.{ts,tsx}',
    '!api/generated/**',
  ],
  coverageDirectory: 'coverage',
  preset: 'jest-expo',
  restoreMocks: true,
  transformIgnorePatterns: [
    'node_modules/(?!(.bun|(jest-)?react-native|@react-native(-community)?|expo(nent)?|@expo(nent)?/.*|@expo-google-fonts/.*|react-navigation|@react-navigation/.*|@sentry/react-native|native-base|react-native-svg))',
  ],
};
