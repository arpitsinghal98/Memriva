import { SplashScreen } from 'expo-router';
import { useEffect } from 'react';

import { useAuth } from '@/auth/auth-provider';

// Run at module load so Expo cannot automatically hide the native splash before
// Firebase has determined the application's initial authentication state.
void SplashScreen.preventAutoHideAsync();

/**
 * Coordinates the native splash screen with Firebase authentication startup.
 *
 * The splash remains visible while authentication is `initializing`. Once
 * Firebase confirms either an authenticated or unauthenticated state, the
 * controller hides the splash and allows the appropriate route to be shown.
 *
 * @returns No visual React content because the native splash owns the UI.
 */
export function AuthSplashController(): null {
  const { status } = useAuth();

  useEffect(() => {
    if (status !== 'initializing') {
      SplashScreen.hide();
    }
  }, [status]);

  return null;
}
