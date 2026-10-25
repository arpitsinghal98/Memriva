import {
  getAuth,
  GoogleAuthProvider,
  signInWithCredential,
  type User,
} from '@react-native-firebase/auth';
import {
  GoogleOneTapSignIn,
  isCancelledResponse,
  isSuccessResponse,
} from 'react-native-nitro-google-signin';

GoogleOneTapSignIn.configure({ webClientId: 'autoDetect' });

/** Describe a completed Firebase session created from a Google account. */
export type GoogleAuthenticatedSession = Readonly<{
  status: 'authenticated';
  user: User;
}>;

/** Describe the user intentionally closing Google's sign-in interface. */
export type GoogleAuthenticationCancelled = Readonly<{
  status: 'cancelled';
}>;

/** Represent every expected outcome of an interactive Google sign-in attempt. */
export type GoogleAuthenticationResult =
  | GoogleAuthenticatedSession
  | GoogleAuthenticationCancelled;

/**
 * Authenticate the user with Google and establish a Firebase session.
 *
 * The Google ID token is exchanged locally for a Firebase credential. Session
 * restoration obtains the Firebase ID token used by the Memriva backend.
 * SDK and configuration failures are deliberately allowed to propagate.
 */
export async function signInWithGoogle(): Promise<GoogleAuthenticationResult> {
  await GoogleOneTapSignIn.checkPlayServices();

  const googleResponse = await GoogleOneTapSignIn.presentExplicitSignIn();

  if (isCancelledResponse(googleResponse)) {
    return { status: 'cancelled' };
  }

  if (!isSuccessResponse(googleResponse)) {
    throw new Error(`Unexpected Google sign-in response: ${googleResponse.type}`);
  }

  const firebaseCredential = GoogleAuthProvider.credential(
    googleResponse.data.idToken,
  );
  const firebaseUserCredential = await signInWithCredential(
    getAuth(),
    firebaseCredential,
  );

  return {
    status: 'authenticated',
    user: firebaseUserCredential.user,
  };
}
