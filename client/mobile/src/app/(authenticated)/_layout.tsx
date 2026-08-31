import { Stack } from 'expo-router';
import type { ReactElement } from 'react';

/**
 * Defines navigation for screens that require an authenticated Memriva user.
 *
 * Access to this route group is controlled by the root layout. Keeping its
 * navigator separate allows authenticated features to grow without coupling
 * their internal navigation to login and account-recovery screens.
 *
 * @returns The navigation stack for authenticated application routes.
 */
export default function AppLayout(): ReactElement {
  return <Stack screenOptions={{ headerShown: false }} />;
}
