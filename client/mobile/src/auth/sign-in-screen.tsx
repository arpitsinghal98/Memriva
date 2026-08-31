import type { ReactElement } from 'react';
import { StyleSheet } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { H1, YStack } from 'tamagui';

/**
 * Provides the entry screen for users without an authenticated Firebase session.
 *
 * Authentication controls and final visual design will be introduced in
 * focused follow-up changes without coupling them to Expo Router's file-based
 * routing layer.
 *
 * @returns The initial Memriva sign-in screen shell.
 */
export function SignInScreen(): ReactElement {
  return (
    <YStack bg="$background" flex={1}>
      <SafeAreaView style={styles.container}>
        <YStack flex={1} items="center" justify="center" p="$6">
          <H1 text="center">Sign in to Memriva</H1>
        </YStack>
      </SafeAreaView>
    </YStack>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
});
