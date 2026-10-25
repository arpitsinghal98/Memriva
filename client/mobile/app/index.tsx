import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

/** Render the temporary entry screen while authentication is connected. */
export default function IndexScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Memriva</Text>
      <StatusBar style="dark" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: 'center',
    backgroundColor: '#F6EFE4',
    flex: 1,
    justifyContent: 'center',
  },
  title: {
    color: '#171714',
    fontSize: 28,
    fontWeight: '600',
  },
});
