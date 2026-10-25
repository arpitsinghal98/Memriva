const configuredApiUrl = process.env.EXPO_PUBLIC_API_URL;

if (configuredApiUrl === undefined || configuredApiUrl.trim() === '') {
  throw new Error('EXPO_PUBLIC_API_URL is required.');
}

const apiUrl = configuredApiUrl.replace(/\/+$/, '');

/** Describe the authentication required for a protected API request. */
type AuthenticatedRequest = Readonly<{
  firebaseIdToken: string;
  method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';
}>;

/** Preserve an unsuccessful HTTP response for reliable error handling. */
export class ApiRequestError extends Error {
  readonly responseBody: string;
  readonly status: number;

  constructor(status: number, responseBody: string) {
    super(`Memriva API request failed with status ${status}.`);
    this.name = 'ApiRequestError';
    this.status = status;
    this.responseBody = responseBody;
  }
}

/** Send an authenticated request and return its untrusted JSON response. */
export async function requestAuthenticatedJson(
  path: `/${string}`,
  request: AuthenticatedRequest,
): Promise<unknown> {
  if (request.firebaseIdToken.trim() === '') {
    throw new Error('A Firebase ID token is required.');
  }

  const response = await fetch(`${apiUrl}${path}`, {
    method: request.method,
    headers: {
      Accept: 'application/json',
      Authorization: `Bearer ${request.firebaseIdToken}`,
    },
  });

  if (!response.ok) {
    throw new ApiRequestError(response.status, await response.text());
  }

  return response.json() as Promise<unknown>;
}
