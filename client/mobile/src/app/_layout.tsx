import { Stack } from 'expo-router';
import type { ReactElement } from 'react';
import { useColorScheme } from 'react-native';
import { TamaguiProvider } from 'tamagui';

import { AuthProvider, useAuth } from '@/auth/auth-provider';
import { AuthSplashController } from '@/auth/auth-splash-controller';
import { tamaguiConfig } from '../../tamagui.config';

/**
 * Defines the root navigation container for the Memriva mobile application.
 *
 * Feature routes will be added under `src/app` as they are implemented.
 *
 * @returns The themed root Expo Router stack with application-wide providers.
 */
export default function RootLayout(): ReactElement {
  const colorScheme = useColorScheme();

  return (
    <TamaguiProvider config={tamaguiConfig} defaultTheme={colorScheme ?? 'light'}>
      <AuthProvider>
        <AuthSplashController />
        <RootNavigator />
      </AuthProvider>
    </TamaguiProvider>
  );
}

/**
 * Selects the routes available for the confirmed Firebase authentication state.
 *
 * Both guards remain false while authentication is initializing, leaving the
 * native splash screen visible. Expo Router automatically removes inaccessible
 * screens from navigation history whenever the authentication state changes.
 *
 * @returns The protected root navigation stack.
 */
function RootNavigator(): ReactElement {
  const { status } = useAuth();

  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Protected guard={status === 'authenticated'}>
        <Stack.Screen name="index" />
      </Stack.Protected>

      <Stack.Protected guard={status === 'unauthenticated'}>
        <Stack.Screen name="auth" />
      </Stack.Protected>
    </Stack>
  );
}
