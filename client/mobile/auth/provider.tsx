import type { User } from '@react-native-firebase/auth';
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type PropsWithChildren,
  type ReactElement,
} from 'react';

import { subscribeToAuthState } from './client';

export type AuthState =
  | Readonly<{ status: 'loading' }>
  | Readonly<{ status: 'signedOut' }>
  | Readonly<{ status: 'signedIn'; user: User }>;

const AuthContext = createContext<AuthState | undefined>(undefined);

/** Makes the current Firebase authentication state available to the app. */
export function AuthProvider({ children }: PropsWithChildren): ReactElement {
  const [authState, setAuthState] = useState<AuthState>({ status: 'loading' });

  useEffect(
    () =>
      subscribeToAuthState((user) => {
        setAuthState(user === null ? { status: 'signedOut' } : { status: 'signedIn', user });
      }),
    [],
  );

  return <AuthContext.Provider value={authState}>{children}</AuthContext.Provider>;
}

/** Return the current auth state and fail if the root provider is missing. */
export function useAuth(): AuthState {
  const authState = useContext(AuthContext);

  if (authState === undefined) {
    throw new Error('useAuth must be called within AuthProvider.');
  }

  return authState;
}
