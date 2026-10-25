import { useCallback, useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import { GoogleSignInButton } from 'react-native-nitro-google-signin';
import { H1, Paragraph, YStack } from 'tamagui';

import { synchronizeAccount, type Account } from '../api/account';
import { signInWithGoogle } from '../auth/google';

type AuthenticationState =
  | Readonly<{ status: 'idle' }>
  | Readonly<{ status: 'signingIn' }>
  | Readonly<{ status: 'synchronizingAccount' }>
  | Readonly<{ status: 'authenticated'; account: Account }>
  | Readonly<{ status: 'error'; message: string }>;

/** Convert an unknown SDK failure into a visible diagnostic message. */
function getAuthenticationErrorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : 'Google authentication failed with an unknown error.';
}

/** Render Memriva's Google authentication entry screen. */
export default function IndexScreen() {
  const [authenticationState, setAuthenticationState] =
    useState<AuthenticationState>({ status: 'idle' });

  const handleGoogleSignIn = useCallback(async (): Promise<void> => {
    setAuthenticationState({ status: 'signingIn' });

    try {
      const result = await signInWithGoogle();

      if (result.status === 'cancelled') {
        setAuthenticationState({ status: 'idle' });
        return;
      }

      setAuthenticationState({ status: 'synchronizingAccount' });
      const account = await synchronizeAccount(result.firebaseIdToken);
      setAuthenticationState({ status: 'authenticated', account });
    } catch (error: unknown) {
      console.error('Google authentication failed.', error);
      setAuthenticationState({
        status: 'error',
        message: getAuthenticationErrorMessage(error),
      });
    }
  }, []);

  const isLoading =
    authenticationState.status === 'signingIn' ||
    authenticationState.status === 'synchronizingAccount';

  return (
    <YStack
      items="center"
      backgroundColor="#F6EFE4"
      flex={1}
      justify="center"
      px="6"
    >
      <YStack items="center" gap="3" mb="8">
        <H1 color="#171714" fontSize="4xl" text="center">
          Memriva
        </H1>
        <Paragraph color="#57544D" fontSize="lg" text="center">
          Your thoughts, remembered.
        </Paragraph>
      </YStack>

      <GoogleSignInButton
        accessibilityLabel="Continue with Google"
        colorScheme="light"
        disabled={isLoading}
        loading={isLoading}
        onPress={handleGoogleSignIn}
        signInBehavior="none"
        size="wide"
      />

      {authenticationState.status === 'synchronizingAccount' ? (
        <Paragraph color="#57544D" mt="5" text="center">
          Preparing your Memriva account…
        </Paragraph>
      ) : null}

      {authenticationState.status === 'authenticated' ? (
        <Paragraph color="#2F6B45" mt="5" text="center">
          Account ready for {authenticationState.account.email}.
        </Paragraph>
      ) : null}

      {authenticationState.status === 'error' ? (
        <Paragraph color="#B42318" mt="5" text="center">
          {authenticationState.message}
        </Paragraph>
      ) : null}

      <StatusBar style="dark" />
    </YStack>
  );
}
