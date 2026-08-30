import { Stack } from 'expo-router';
import type { ReactElement } from 'react';

/**
 * Defines the root navigation container for the Memriva mobile application.
 *
 * Feature routes will be added under `src/app` as they are implemented.
 *
 * @returns The root Expo Router stack.
 */
export default function RootLayout(): ReactElement {
  return <Stack screenOptions={{ headerShown: false }} />;
}
