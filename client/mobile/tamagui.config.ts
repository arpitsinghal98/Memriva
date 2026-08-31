import { defaultConfig } from '@tamagui/config/v5';
import { createTamagui } from 'tamagui';

/**
 * Typed design-system configuration shared by every Memriva interface.
 *
 * The default Tamagui v5 configuration provides the initial themes, tokens,
 * typography, spacing, and responsive breakpoints. Memriva-specific design
 * decisions can be introduced here without scattering visual constants across
 * screens and components.
 */
export const tamaguiConfig = createTamagui(defaultConfig);

/** Complete type of the Memriva Tamagui design-system configuration. */
export type TamaguiConfig = typeof tamaguiConfig;

declare module 'tamagui' {
  /** Makes Memriva's themes and tokens available to Tamagui component props. */
  interface TamaguiCustomConfig extends TamaguiConfig {}
}

export default tamaguiConfig;
