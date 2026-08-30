import { useSyncExternalStore } from 'react';
import {
  type ColorSchemeName,
  useColorScheme as useRNColorScheme,
} from 'react-native';

/**
 * Registers the hydration store subscription required by `useSyncExternalStore`.
 *
 * Hydration does not emit events, so the returned cleanup function is intentionally empty.
 *
 * @returns A cleanup function for the subscription.
 */
function subscribeToHydration(): () => void {
  return () => {};
}

/** Returns the hydration state in a browser. */
function getClientSnapshot(): boolean {
  return true;
}

/** Returns the hydration state during static rendering. */
function getServerSnapshot(): boolean {
  return false;
}

/**
 * Returns the active color scheme while keeping server and client renders aligned.
 *
 * Static web output uses the light scheme. After hydration, the hook returns the
 * color scheme reported by React Native without setting state inside an effect.
 *
 * @returns The current React Native color scheme.
 */
export function useColorScheme(): ColorSchemeName {
  const hasHydrated = useSyncExternalStore(
    subscribeToHydration,
    getClientSnapshot,
    getServerSnapshot,
  );

  const colorScheme = useRNColorScheme();

  if (hasHydrated) {
    return colorScheme;
  }

  return 'light';
}
