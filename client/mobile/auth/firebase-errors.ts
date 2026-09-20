type FirebaseAuthError = Error & Readonly<{ code: string }>;

/** Return a user-facing sign-in failure or null for an unexpected error. */
export function getSignInErrorMessage(error: unknown): string | null {
  if (!isFirebaseAuthError(error)) {
    return null;
  }

  switch (error.code) {
    case 'auth/invalid-credential':
    case 'auth/user-not-found':
    case 'auth/wrong-password':
      return 'The email or password is incorrect.';
    case 'auth/invalid-email':
      return 'Enter a valid email address.';
    case 'auth/user-disabled':
      return 'This account has been disabled.';
    case 'auth/too-many-requests':
      return 'Too many sign-in attempts. Please wait and try again.';
    case 'auth/network-request-failed':
      return 'Check your internet connection and try again.';
    default:
      return 'Firebase could not sign you in. Please try again.';
  }
}

/** Return a user-facing signup failure or null for an unexpected error. */
export function getSignUpErrorMessage(error: unknown): string | null {
  if (!isFirebaseAuthError(error)) {
    return null;
  }

  switch (error.code) {
    case 'auth/email-already-in-use':
      return 'An account already exists for this email address.';
    case 'auth/invalid-email':
      return 'Enter a valid email address.';
    case 'auth/weak-password':
      return 'Choose a stronger password.';
    case 'auth/operation-not-allowed':
      return 'Email signup is not enabled.';
    case 'auth/too-many-requests':
      return 'Too many signup attempts. Please wait and try again.';
    case 'auth/network-request-failed':
      return 'Check your internet connection and try again.';
    default:
      return 'Firebase could not create your account. Please try again.';
  }
}

/** Return a user-facing verification failure or null for an unexpected error. */
export function getEmailVerificationErrorMessage(error: unknown): string | null {
  if (!isFirebaseAuthError(error)) {
    return null;
  }

  switch (error.code) {
    case 'auth/too-many-requests':
      return 'Too many verification attempts. Please wait and try again.';
    case 'auth/network-request-failed':
      return 'Check your internet connection and try again.';
    default:
      return 'Firebase could not verify your email. Please try again.';
  }
}

function isFirebaseAuthError(error: unknown): error is FirebaseAuthError {
  return (
    error instanceof Error &&
    'code' in error &&
    typeof error.code === 'string' &&
    error.code.startsWith('auth/')
  );
}
