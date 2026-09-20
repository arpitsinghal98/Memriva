import type { ReactElement } from 'react';
import { Text, YStack } from 'tamagui';

/** Provides a temporary root route while the first product screen is designed. */
export default function IndexScreen(): ReactElement {
  return (
    <YStack
      background="#F5EDE1"
      flex={1}
      items="center"
      justify="center"
    >
      <Text>Memriva</Text>
    </YStack>
  );
}
