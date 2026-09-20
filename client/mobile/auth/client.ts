import {
  createUserWithEmailAndPassword,
  getAuth,
  onAuthStateChanged,
  signInWithEmailAndPassword,
  signOut,
  type Auth,
  type Unsubscribe,
  type User,
  type UserCredential,
} from '@react-native-firebase/auth';

const firebaseAuth: Auth = getAuth();

export type AuthStateListener = (user: User | null) => void;

/**
 * Observe the persisted Firebase session and all later authentication changes.
 *
 * The returned function must be called when the observer is no longer needed.
 */
export function subscribeToAuthState(listener: AuthStateListener): Unsubscribe {
  return onAuthStateChanged(firebaseAuth, listener);
}

/**
 * Create a Firebase account using an email address and password.
 *
 * Firebase errors are intentionally allowed to reach the caller so the UI can
 * present the exact failure instead of treating an unsuccessful request as a
 * successful one.
 */
export function createEmailAccount(
  email: string,
  password: string,
): Promise<UserCredential> {
  return createUserWithEmailAndPassword(firebaseAuth, email, password);
}

/** Sign in to an existing Firebase account using email and password. */
export function signInWithEmail(email: string, password: string): Promise<UserCredential> {
  return signInWithEmailAndPassword(firebaseAuth, email, password);
}

/** Sign out the currently authenticated Firebase user. */
export function signOutCurrentUser(): Promise<void> {
  return signOut(firebaseAuth);
}
