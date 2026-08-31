import { onAuthStateChanged, type User } from '@react-native-firebase/auth';
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type PropsWithChildren,
  type ReactElement,
} from 'react';

import { firebaseAuth } from '@/auth/firebase';

/**
 * Complete Firebase authentication lifecycle exposed to the mobile application.
 *
 * `initializing` means Firebase has not confirmed whether a persisted native
 * session exists. Keeping this state separate prevents a temporary `null` user
 * from being mistaken for a signed-out user during application startup.
 */
export type AuthState =
  | { readonly status: 'initializing'; readonly user: null }
  | { readonly status: 'unauthenticated'; readonly user: null }
  | { readonly status: 'authenticated'; readonly user: User };

const AuthContext = createContext<AuthState | undefined>(undefined);

/**
 * Builds the fastest safe initial state from Firebase's native user cache.
 *
 * A cached user can be used immediately. A missing cached user is not treated
 * as signed out until the first auth-state listener event confirms it because
 * Firebase may still be restoring the persisted session on some platforms.
 *
 * @returns The initial authentication state for the provider.
 */
function getInitialAuthState(): AuthState {
  const cachedUser = firebaseAuth.currentUser;

  if (cachedUser === null) {
    return { status: 'initializing', user: null };
  }

  return { status: 'authenticated', user: cachedUser };
}

/**
 * Owns the application-wide Firebase authentication state.
 *
 * The provider subscribes once to the native Firebase SDK. The first event
 * confirms startup authentication, while later events keep the application in
 * sync when a user signs in or signs out. The returned unsubscribe function is
 * used automatically when the provider unmounts.
 *
 * @param props - React children that need access to Firebase authentication.
 * @returns A context provider containing the current authentication state.
 */
export function AuthProvider({ children }: PropsWithChildren): ReactElement {
  const [authState, setAuthState] = useState<AuthState>(getInitialAuthState);

  useEffect(() => {
    return onAuthStateChanged(firebaseAuth, (user: User | null) => {
      setAuthState(
        user === null
          ? { status: 'unauthenticated', user: null }
          : { status: 'authenticated', user },
      );
    });
  }, []);

  return <AuthContext.Provider value={authState}>{children}</AuthContext.Provider>;
}

/**
 * Reads the current Firebase authentication state from {@link AuthProvider}.
 *
 * Throwing outside the provider turns a wiring mistake into an immediate,
 * descriptive development error instead of returning an ambiguous fallback.
 *
 * @returns The strictly typed current authentication state.
 * @throws {Error} When called outside an {@link AuthProvider}.
 */
export function useAuth(): AuthState {
  const authState = useContext(AuthContext);

  if (authState === undefined) {
    throw new Error('useAuth must be used within an AuthProvider.');
  }

  return authState;
}
