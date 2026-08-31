import type { ReactElement } from 'react';
import { StyleSheet, Text, View } from 'react-native';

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
    <View style={styles.container}>
      <Text>Sign in to Memriva</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
    flex: 1,
    justifyContent: 'center',
  },
});
