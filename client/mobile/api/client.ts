import { getCurrentUserIdToken } from '../auth/client';
import { apiBaseUrl } from './config';

/** Error returned by the Memriva API for a non-successful HTTP response. */
export class ApiError extends Error {
  readonly responseBody: unknown;
  readonly status: number;

  constructor(status: number, responseBody: unknown) {
    super(`Memriva API request failed with HTTP ${status}.`);
    this.name = 'ApiError';
    this.status = status;
    this.responseBody = responseBody;
  }
}

/** Send an authenticated request and return its untrusted response body. */
export async function authenticatedApiRequest(
  path: string,
  request: RequestInit = {},
): Promise<unknown> {
  const idToken = await getCurrentUserIdToken();
  const headers = new Headers(request.headers);

  headers.set('Accept', 'application/json');
  headers.set('Authorization', `Bearer ${idToken}`);

  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...request,
    headers,
  });
  const responseBody = await readResponseBody(response);

  if (!response.ok) {
    throw new ApiError(response.status, responseBody);
  }

  return responseBody;
}

async function readResponseBody(response: Response): Promise<unknown> {
  const text = await response.text();

  if (text === '') {
    return null;
  }

  if (response.headers.get('content-type')?.includes('application/json')) {
    return JSON.parse(text) as unknown;
  }

  return text;
}
