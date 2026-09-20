import { StyleSheet, Text, View } from 'react-native';

/** Provides a temporary root route while the first product screen is designed. */
export default function IndexScreen() {
  return (
    <View style={styles.container}>
      <Text>Memriva</Text>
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
