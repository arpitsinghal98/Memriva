import { Link } from 'expo-router';
import { useState, type ReactElement } from 'react';
import { Button, H1, Paragraph, Text, YStack } from 'tamagui';

import { createEmailAccount } from './client';
import { getSignUpErrorMessage } from './firebase-errors';
import type { SignUpValues } from './schema';
import { SignUpForm } from './sign-up-form';

/** Creates a Firebase account and lets the auth provider provision Neon. */
export function SignUpScreen(): ReactElement {
  const [submissionError, setSubmissionError] = useState<string | null>(null);

  async function handleSignUp(values: SignUpValues): Promise<void> {
    setSubmissionError(null);

    try {
      await createEmailAccount(values.email, values.password);
    } catch (error: unknown) {
      const message = getSignUpErrorMessage(error);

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
          <H1>Create your account</H1>
          <Paragraph>Start building your memory with Memriva.</Paragraph>
        </YStack>

        {submissionError ? (
          <Text color="$red10" role="alert">
            {submissionError}
          </Text>
        ) : null}

        <SignUpForm onSubmit={handleSignUp} />

        <Link asChild href="/">
          <Button>Back to sign in</Button>
        </Link>
      </YStack>
    </YStack>
  );
}
