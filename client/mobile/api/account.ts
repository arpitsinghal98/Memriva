import { z } from 'zod';

import { requestAuthenticatedJson } from './client';

const accountResponseSchema = z.strictObject({
  id: z.uuid(),
  email: z.email(),
  display_name: z.string().nullable(),
  avatar_url: z.url().nullable(),
  created_at: z.iso.datetime({ offset: true }),
  updated_at: z.iso.datetime({ offset: true }),
});

/** Represent a Memriva account returned by the backend. */
export type Account = Readonly<{
  id: string;
  email: string;
  displayName: string | null;
  avatarUrl: string | null;
  createdAt: string;
  updatedAt: string;
}>;

/** Create or retrieve the authenticated user's permanent Memriva account. */
export async function synchronizeAccount(
  firebaseIdToken: string,
): Promise<Account> {
  const payload = await requestAuthenticatedJson('/v1/account', {
    method: 'PUT',
    firebaseIdToken,
  });
  const response = accountResponseSchema.parse(payload);

  return {
    id: response.id,
    email: response.email,
    displayName: response.display_name,
    avatarUrl: response.avatar_url,
    createdAt: response.created_at,
    updatedAt: response.updated_at,
  };
}
