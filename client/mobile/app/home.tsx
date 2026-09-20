import { useState, type ReactElement } from 'react';
import { Button, H1, YStack } from 'tamagui';

import { signOutCurrentUser } from '../auth/client';

/** Provides a temporary signed-in route while the product home is designed. */
export default function HomeScreen(): ReactElement {
  const [isSigningOut, setIsSigningOut] = useState(false);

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
    <YStack background="#F5EDE1" flex={1} gap="$6" items="center" justify="center">
      <H1>Home</H1>
      <Button disabled={isSigningOut} onPress={handleSignOut}>
        {isSigningOut ? 'Signing out…' : 'Sign out'}
      </Button>
    </YStack>
  );
}
