import { getAuth, type Auth } from '@react-native-firebase/auth';

/**
 * Shared native Firebase Authentication instance for the Memriva mobile app.
 *
 * The native Firebase SDK owns session persistence and ID-token refresh. Keeping
 * the instance here gives Memriva one integration boundary instead of creating
 * or importing Firebase Auth independently throughout the application.
 */
export const firebaseAuth: Auth = getAuth();
