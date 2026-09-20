import {
  createUserWithEmailAndPassword,
  getAuth,
  getIdToken,
  onAuthStateChanged,
  reload,
  sendEmailVerification,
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

/** Return a valid ID token for the current Firebase user. */
export function getCurrentUserIdToken(): Promise<string> {
  return getIdToken(requireCurrentUser());
}

/** Refresh and return the current user's ID token with the latest Firebase claims. */
export function refreshCurrentUserIdToken(): Promise<string> {
  return getIdToken(requireCurrentUser(), true);
}

/** Send a verification email to the current Firebase user. */
export function sendCurrentUserEmailVerification(): Promise<void> {
  return sendEmailVerification(requireCurrentUser());
}

/** Reload and return the authoritative current Firebase user. */
export async function refreshCurrentUserEmailVerification(): Promise<User> {
  const user = requireCurrentUser();

  await reload(user);

  const refreshedUser = requireCurrentUser();

  if (refreshedUser.uid !== user.uid) {
    throw new Error('The Firebase user changed while email verification was refreshing.');
  }

  return refreshedUser;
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

function requireCurrentUser(): User {
  const user = firebaseAuth.currentUser;

  if (user === null) {
    throw new Error('An authenticated Firebase user is required.');
  }

  return user;
}
