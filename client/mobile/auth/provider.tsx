import type { User } from '@react-native-firebase/auth';
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type PropsWithChildren,
  type ReactElement,
} from 'react';

import { provisionAccount, type Account } from '../api/account';
import {
  refreshCurrentUserEmailVerification,
  refreshCurrentUserIdToken,
  subscribeToAuthState,
} from './client';

export type AuthState =
  | Readonly<{ status: 'loading' }>
  | Readonly<{ status: 'signedOut' }>
  | Readonly<{
      checkEmailVerification: () => Promise<boolean>;
      status: 'verificationRequired';
      user: User;
    }>
  | Readonly<{ account: Account; status: 'signedIn'; user: User }>
  | Readonly<{ error: Error; status: 'error' }>;

const AuthContext = createContext<AuthState | undefined>(undefined);

/** Makes the current Firebase authentication state available to the app. */
export function AuthProvider({ children }: PropsWithChildren): ReactElement {
  const [authState, setAuthState] = useState<AuthState>({ status: 'loading' });

  useEffect(() => {
    let active = true;
    let revision = 0;

    function provisionVerifiedUser(user: User, requestRevision: number): void {
      setAuthState({ status: 'loading' });

      void refreshCurrentUserIdToken()
        .then(() => provisionAccount())
        .then((account) => {
          if (active && requestRevision === revision) {
            setAuthState({ account, status: 'signedIn', user });
          }
        })
        .catch((error: unknown) => {
          if (active && requestRevision === revision) {
            setAuthState({ error: normalizeError(error), status: 'error' });
          }
        });
    }

    async function checkEmailVerification(requestRevision: number): Promise<boolean> {
      const refreshedUser = await refreshCurrentUserEmailVerification();

      if (!refreshedUser.emailVerified) {
        return false;
      }

      if (active && requestRevision === revision) {
        provisionVerifiedUser(refreshedUser, requestRevision);
      }

      return true;
    }

    const unsubscribe = subscribeToAuthState((user) => {
      revision += 1;
      const requestRevision = revision;

      if (user === null) {
        setAuthState({ status: 'signedOut' });
        return;
      }

      if (!user.emailVerified) {
        setAuthState({
          checkEmailVerification: () => checkEmailVerification(requestRevision),
          status: 'verificationRequired',
          user,
        });
        return;
      }

      provisionVerifiedUser(user, requestRevision);
    });

    return () => {
      active = false;
      revision += 1;
      unsubscribe();
    };
  }, []);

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

function normalizeError(error: unknown): Error {
  if (error instanceof Error) {
    return error;
  }

  return new Error('Account provisioning failed with a non-Error value.', { cause: error });
}
