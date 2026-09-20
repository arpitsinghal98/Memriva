import { Link } from 'expo-router';
import { useState, type ReactElement } from 'react';
import { Button, H1, Paragraph, Text, YStack } from 'tamagui';

import { signInWithEmail } from './client';
import { getSignInErrorMessage } from './firebase-errors';
import type { SignInValues } from './schema';
import { SignInForm } from './sign-in-form';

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

        <Link asChild href="/signup">
          <Button>Create account</Button>
        </Link>
      </YStack>
    </YStack>
  );
}
