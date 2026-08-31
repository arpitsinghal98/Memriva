import { Stack } from 'expo-router';
import type { ReactElement } from 'react';

/**
 * Defines navigation for screens available without an authenticated session.
 *
 * Login, registration, and account-recovery routes share this navigator while
 * access to the entire group is controlled by the root authentication state.
 *
 * @returns The navigation stack for unauthenticated application routes.
 */
export default function UnauthenticatedLayout(): ReactElement {
  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Screen name="sign-in" />
    </Stack>
  );
}
