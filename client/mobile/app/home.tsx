import type { ReactElement } from 'react';
import { StyleSheet, Text, View } from 'react-native';

/** Provides a temporary signed-in route while the product home is designed. */
export default function HomeScreen(): ReactElement {
  return (
    <View style={styles.container}>
      <Text>Home</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
    backgroundColor: '#F5EDE1',
    flex: 1,
    justifyContent: 'center',
  },
});
