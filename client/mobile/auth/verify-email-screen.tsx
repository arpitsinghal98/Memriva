import { useState, type ReactElement } from 'react';
import { Button, H1, Paragraph, Text, YStack } from 'tamagui';

import {
  sendCurrentUserEmailVerification,
  signOutCurrentUser,
} from './client';
import { getEmailVerificationErrorMessage } from './firebase-errors';
import { useAuth } from './provider';

/** Blocks app access until Firebase confirms ownership of the email address. */
export function VerifyEmailScreen(): ReactElement {
  const authState = useAuth();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [hasSentEmail, setHasSentEmail] = useState(false);
  const [isChecking, setIsChecking] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [isSigningOut, setIsSigningOut] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  if (authState.status !== 'verificationRequired') {
    throw new Error('VerifyEmailScreen requires the verificationRequired auth state.');
  }

  const verificationState = authState;
  const isBusy = isChecking || isSending || isSigningOut;

  async function handleSendEmail(): Promise<void> {
    setErrorMessage(null);
    setStatusMessage(null);
    setIsSending(true);

    try {
      await sendCurrentUserEmailVerification();
      setHasSentEmail(true);
      setStatusMessage('Verification email sent. Check your inbox and spam folder.');
    } catch (error: unknown) {
      const message = getEmailVerificationErrorMessage(error);

      if (message === null) {
        throw error;
      }

      setErrorMessage(message);
    } finally {
      setIsSending(false);
    }
  }

  async function handleCheckVerification(): Promise<void> {
    setErrorMessage(null);
    setStatusMessage(null);
    setIsChecking(true);

    try {
      const isVerified = await verificationState.checkEmailVerification();

      if (!isVerified) {
        setStatusMessage('Your email is not verified yet. Open the link and try again.');
        setIsChecking(false);
      }
    } catch (error: unknown) {
      setIsChecking(false);

      const message = getEmailVerificationErrorMessage(error);

      if (message === null) {
        throw error;
      }

      setErrorMessage(message);
    }
  }

  async function handleSignOut(): Promise<void> {
    setIsSigningOut(true);

    try {
      await signOutCurrentUser();
    } catch (error: unknown) {
      setIsSigningOut(false);
      throw error;
    }
  }

  return (
    <YStack background="#F5EDE1" flex={1} justify="center" px="$6">
      <YStack gap="$6" maxW={440} self="center" width="100%">
        <YStack gap="$2">
          <H1>Verify your email</H1>
          <Paragraph>
            Verify {verificationState.user.email ?? 'your email address'} before continuing to
            Memriva.
          </Paragraph>
        </YStack>

        {errorMessage ? (
          <Text color="$red10" role="alert">
            {errorMessage}
          </Text>
        ) : null}

        {statusMessage ? <Text>{statusMessage}</Text> : null}

        <YStack gap="$3">
          <Button disabled={isBusy} onPress={handleSendEmail}>
            {isSending
              ? 'Sending…'
              : hasSentEmail
                ? 'Resend verification email'
                : 'Send verification email'}
          </Button>
          <Button disabled={isBusy} onPress={handleCheckVerification}>
            {isChecking ? 'Checking…' : "I've verified my email"}
          </Button>
          <Button disabled={isBusy} onPress={handleSignOut}>
            {isSigningOut ? 'Signing out…' : 'Sign out'}
          </Button>
        </YStack>
      </YStack>
    </YStack>
  );
}
