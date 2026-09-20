const apiUrl = process.env.EXPO_PUBLIC_API_URL;

if (apiUrl === undefined || apiUrl === '') {
  throw new Error('EXPO_PUBLIC_API_URL is required.');
}

/** Base URL used for every request to the Memriva backend. */
export const apiBaseUrl: string = apiUrl;
