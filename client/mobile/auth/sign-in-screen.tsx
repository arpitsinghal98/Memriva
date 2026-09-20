import { useState, type ReactElement } from 'react';
import { H1, Paragraph, Text, YStack } from 'tamagui';

import { signInWithEmail } from './client';
import { SignInForm } from './sign-in-form';
import type { SignInValues } from './sign-in-schema';

/** Composes the email form with Firebase authentication and visible failures. */
export function SignInScreen(): ReactElement {
  const [submissionError, setSubmissionError] = useState<string | null>(null);

  async function handleSignIn(values: SignInValues): Promise<void> {
    setSubmissionError(null);

    try {
      await signInWithEmail(values.email, values.password);
    } catch (error: unknown) {
      const message = getSignInErrorMessage(error);

      if (message === null) {
        throw error;
      }

      setSubmissionError(message);
    }
  }

  return (
    <YStack background="#F5EDE1" flex={1} justify="center" px="$6">
      <YStack gap="$6" maxW={440} self="center" width="100%">
        <YStack gap="$2">
          <H1>Welcome back</H1>
          <Paragraph>Sign in to continue to Memriva.</Paragraph>
        </YStack>

        {submissionError ? (
          <Text color="$red10" role="alert">
            {submissionError}
          </Text>
        ) : null}

        <SignInForm onSubmit={handleSignIn} />
      </YStack>
    </YStack>
  );
}

type FirebaseAuthError = Error & Readonly<{ code: string }>;

function getSignInErrorMessage(error: unknown): string | null {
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

function isFirebaseAuthError(error: unknown): error is FirebaseAuthError {
  return (
    error instanceof Error &&
    'code' in error &&
    typeof error.code === 'string' &&
    error.code.startsWith('auth/')
  );
}
