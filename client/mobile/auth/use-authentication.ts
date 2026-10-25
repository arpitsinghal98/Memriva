import {
  getAuth,
  getIdToken,
  onAuthStateChanged,
  type User,
} from '@react-native-firebase/auth';
import { useCallback, useEffect, useState } from 'react';

import { synchronizeAccount, type Account } from '../api/account';
import { signInWithGoogle } from './google';

/** Represent every state in Memriva's authentication lifecycle. */
export type AuthenticationState =
  | Readonly<{ status: 'restoringSession' }>
  | Readonly<{ status: 'idle' }>
  | Readonly<{ status: 'signingIn' }>
  | Readonly<{ status: 'synchronizingAccount' }>
  | Readonly<{ status: 'authenticated'; account: Account }>
  | Readonly<{ status: 'error'; message: string }>;

/** Expose the authenticated account lifecycle to the application UI. */
export type Authentication = Readonly<{
  state: AuthenticationState;
  isLoading: boolean;
  signIn: () => Promise<void>;
}>;

type PendingAccountLoad = Readonly<{
  firebaseUid: string;
  promise: Promise<Account>;
}>;

let pendingAccountLoad: PendingAccountLoad | null = null;

/** Convert an unknown authentication failure into a visible diagnostic. */
function getAuthenticationErrorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : 'Authentication failed with an unknown error.';
}

/** Load the permanent Memriva account for one Firebase user. */
function loadAccount(user: User): Promise<Account> {
  if (pendingAccountLoad?.firebaseUid === user.uid) {
    return pendingAccountLoad.promise;
  }

  const promise = getIdToken(user).then(synchronizeAccount);
  pendingAccountLoad = { firebaseUid: user.uid, promise };

  const clearPendingLoad = (): void => {
    if (pendingAccountLoad?.promise === promise) {
      pendingAccountLoad = null;
    }
  };
  void promise.then(clearPendingLoad, clearPendingLoad);

  return promise;
}

/** Restore and maintain Memriva's Firebase-backed authentication session. */
export function useAuthentication(): Authentication {
  const [state, setState] = useState<AuthenticationState>({
    status: 'restoringSession',
  });

  useEffect(() => {
    let isSubscribed = true;
    let sessionRevision = 0;

    const unsubscribe = onAuthStateChanged(
      getAuth(),
      (user) => {
        const currentRevision = ++sessionRevision;

        if (user === null) {
          setState({ status: 'idle' });
          return;
        }

        setState({ status: 'synchronizingAccount' });

        void loadAccount(user)
          .then((account) => {
            if (isSubscribed && currentRevision === sessionRevision) {
              setState({ status: 'authenticated', account });
            }
          })
          .catch((error: unknown) => {
            if (isSubscribed && currentRevision === sessionRevision) {
              console.error('Account synchronization failed.', error);
              setState({
                status: 'error',
                message: getAuthenticationErrorMessage(error),
              });
            }
          });
      },
      (error) => {
        if (isSubscribed) {
          console.error('Firebase session restoration failed.', error);
          setState({
            status: 'error',
            message: getAuthenticationErrorMessage(error),
          });
        }
      },
    );

    return () => {
      isSubscribed = false;
      sessionRevision += 1;
      unsubscribe();
    };
  }, []);

  const signIn = useCallback(async (): Promise<void> => {
    setState({ status: 'signingIn' });

    try {
      const result = await signInWithGoogle();

      if (result.status === 'cancelled') {
        setState((currentState) =>
          currentState.status === 'signingIn'
            ? { status: 'idle' }
            : currentState,
        );
      }
    } catch (error: unknown) {
      console.error('Google authentication failed.', error);
      setState({
        status: 'error',
        message: getAuthenticationErrorMessage(error),
      });
    }
  }, []);

  return {
    state,
    isLoading:
      state.status === 'restoringSession' ||
      state.status === 'signingIn' ||
      state.status === 'synchronizingAccount',
    signIn,
  };
}
