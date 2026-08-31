import {
  signInWithEmailAndPassword,
  type UserCredential,
} from '@react-native-firebase/auth';

import { firebaseAuth } from '@/auth/firebase';

/** Credentials required by Firebase email-and-password authentication. */
export interface EmailPasswordCredentials {
  /** User-controlled email address; surrounding whitespace is ignored. */
  readonly email: string;
  /** Exact password supplied by the user; whitespace is preserved. */
  readonly password: string;
}

/**
 * Authenticates an existing Firebase user with an email address and password.
 *
 * The native Firebase SDK owns credential verification, session persistence,
 * and auth-state notification. Successful authentication is observed by
 * {@link AuthProvider}; callers therefore do not perform navigation manually.
 * Firebase errors intentionally propagate so the presentation layer can map
 * their typed error codes to appropriate user-facing messages.
 *
 * @param credentials - Email address and exact password entered by the user.
 * @returns The Firebase credential produced for the authenticated user.
 */
export function signInWithEmailPassword(
  credentials: EmailPasswordCredentials,
): Promise<UserCredential> {
  return signInWithEmailAndPassword(
    firebaseAuth,
    credentials.email.trim(),
    credentials.password,
  );
}
