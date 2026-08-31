import type { ReactElement } from 'react';
import { StyleSheet, View } from 'react-native';

/**
 * Provides the temporary root screen while Memriva features are introduced.
 *
 * @returns An empty application surface.
 */
export default function IndexScreen(): ReactElement {
  return <View style={styles.container} />;
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
});
