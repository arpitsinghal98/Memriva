import {
  provisionAccount as provisionAccountRequest,
  type AccountResponse,
} from './generated';
import { apiClient } from './client';

export type Account = Readonly<AccountResponse>;

/** Create the authenticated Neon account or return its existing record. */
export async function provisionAccount(): Promise<Account> {
  const { data } = await provisionAccountRequest({ client: apiClient });

  return data;
}
