import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

/** Defines navigation and shared system UI for every Memriva route. */
export default function RootLayout() {
  return (
    <>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerShown: false }} />
    </>
  );
}
