import { getCurrentUserIdToken } from '../auth/client';
import { apiBaseUrl } from './config';
import { createClient } from './generated/client';

/**
 * Configured client used for requests to the Memriva API.
 *
 * The generated SDK requests a Firebase ID token only for endpoints marked as
 * protected in the backend's OpenAPI contract.
 */
export const apiClient = createClient({
  auth: getCurrentUserIdToken,
  baseUrl: apiBaseUrl,
  throwOnError: true,
});
