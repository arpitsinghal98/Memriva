import { Stack } from 'expo-router';

/** Define the root navigation container for the Memriva application. */
export default function RootLayout() {
  return <Stack screenOptions={{ headerShown: false }} />;
}
