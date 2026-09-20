import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import type { ReactElement } from 'react';
import { TamaguiProvider } from 'tamagui';

import { AuthProvider, useAuth } from '../auth/provider';
import { tamaguiConfig } from '../tamagui.config';

/** Defines navigation and shared system UI for every Memriva route. */
export default function RootLayout(): ReactElement {
  return (
    <TamaguiProvider config={tamaguiConfig} defaultTheme="light">
      <AuthProvider>
        <RootNavigator />
      </AuthProvider>
    </TamaguiProvider>
  );
}

/** Exposes only the routes permitted by the current authentication state. */
function RootNavigator(): ReactElement | null {
  const authState = useAuth();

  if (authState.status === 'loading') {
    return null;
  }

  if (authState.status === 'error') {
    throw authState.error;
  }

  return (
    <>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerShown: false }}>
        <Stack.Protected guard={authState.status === 'signedOut'}>
          <Stack.Screen name="index" />
          <Stack.Screen name="signup" />
        </Stack.Protected>
        <Stack.Protected guard={authState.status === 'verificationRequired'}>
          <Stack.Screen name="verify-email" />
        </Stack.Protected>
        <Stack.Protected guard={authState.status === 'signedIn'}>
          <Stack.Screen name="home" />
        </Stack.Protected>
      </Stack>
    </>
  );
}
