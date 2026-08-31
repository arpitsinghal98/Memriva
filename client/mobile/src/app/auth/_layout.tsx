import { Stack } from 'expo-router';
import type { ReactElement } from 'react';

/**
 * Defines navigation for screens available without an authenticated session.
 *
 * Login, registration, and account-recovery routes share this navigator while
 * access to the entire route segment is controlled by the root authentication
 * state.
 *
 * @returns The navigation stack for authentication routes.
 */
export default function AuthenticationLayout(): ReactElement {
  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Screen name="sign-in" />
    </Stack>
  );
}
