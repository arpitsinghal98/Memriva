import { StatusBar } from 'expo-status-bar';
import { GoogleSignInButton } from 'react-native-nitro-google-signin';
import { H1, Paragraph, YStack } from 'tamagui';

import { useAuthentication } from '../auth/use-authentication';

/** Render Memriva's Google authentication entry screen. */
export default function IndexScreen() {
  const authentication = useAuthentication();
  const authenticationState = authentication.state;
  const showSignInButton =
    authenticationState.status === 'idle' ||
    authenticationState.status === 'signingIn' ||
    authenticationState.status === 'error';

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

      {showSignInButton ? (
        <GoogleSignInButton
          accessibilityLabel="Continue with Google"
          colorScheme="light"
          disabled={authentication.isLoading}
          loading={authentication.isLoading}
          onPress={authentication.signIn}
          signInBehavior="none"
          size="wide"
        />
      ) : null}

      {authenticationState.status === 'restoringSession' ? (
        <Paragraph color="#57544D" mt="5" text="center">
          Restoring your session…
        </Paragraph>
      ) : null}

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
