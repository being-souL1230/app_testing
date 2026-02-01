module.exports = function (api) {
  api.cache(true);
  return {
    presets: ['babel-preset-expo'],
    plugins: [
      'expo-router/babel',   // 👈 YE LINE MISSING THI (MAIN FIX)
      [
        'module:react-native-dotenv',
        {
          envName: 'EXPO_PUBLIC_BACKEND_URL',
          moduleName: '@env',
          path: '.env',
          safe: false,
          allowUndefined: true,
          verbose: false,
        },
      ],
    ],
  };
};
