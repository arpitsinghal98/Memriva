import type { ReactElement } from 'react';
import { StyleSheet } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { H1, Paragraph, ScrollView, YStack } from 'tamagui';

import { SignInForm } from '@/auth/sign-in-form';

/**
 * Provides the entry screen for users without an authenticated Firebase session.
 *
 * The screen owns responsive layout and safe-area behavior, while
 * {@link SignInForm} owns validation and authentication submission. It remains
 * independent of Expo Router because the application-wide auth state controls
 * navigation after Firebase confirms a session.
 *
 * @returns The complete Memriva sign-in screen.
 */
export function SignInScreen(): ReactElement {
  return (
    <YStack bg="$background" flex={1}>
      <SafeAreaView style={styles.container}>
        <ScrollView
          contentContainerStyle={{ grow: 1 }}
          keyboardShouldPersistTaps="handled">
          <YStack gap="$6" justify="center" maxW={480} p="$6" self="center" width="100%">
            <YStack gap="$2">
              <H1>Sign in to Memriva</H1>
              <Paragraph color="$color10">Continue to your notes and recordings.</Paragraph>
            </YStack>

            <SignInForm />
          </YStack>
        </ScrollView>
      </SafeAreaView>
    </YStack>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
});
