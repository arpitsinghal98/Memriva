import { defaultConfig } from '@tamagui/config/v6';
import { createTamagui } from 'tamagui';

/** Configure the shared Tamagui themes, tokens, and component defaults. */
export const tamaguiConfig = createTamagui(defaultConfig);

export default tamaguiConfig;

type MemrivaTamaguiConfig = typeof tamaguiConfig;

declare module 'tamagui' {
  interface TamaguiCustomConfig extends MemrivaTamaguiConfig {}
}
