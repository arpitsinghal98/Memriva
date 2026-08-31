import { Stack } from 'expo-router';
import type { ReactElement } from 'react';

import { AuthProvider } from '@/auth/auth-provider';
import { AuthSplashController } from '@/auth/auth-splash-controller';

/**
 * Defines the root navigation container for the Memriva mobile application.
 *
 * Feature routes will be added under `src/app` as they are implemented.
 *
 * @returns The root Expo Router stack with application-wide providers.
 */
export default function RootLayout(): ReactElement {
  return (
    <AuthProvider>
      <AuthSplashController />
      <Stack screenOptions={{ headerShown: false }} />
    </AuthProvider>
  );
}
