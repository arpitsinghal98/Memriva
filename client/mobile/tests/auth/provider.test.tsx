import type { User } from '@react-native-firebase/auth';
import { act, render, screen, waitFor } from '@testing-library/react-native';
import { useEffect, type ReactElement } from 'react';
import { Text } from 'react-native';

import { provisionAccount, type Account } from '../../api/account';
import {
  refreshCurrentUserEmailVerification,
  refreshCurrentUserIdToken,
  subscribeToAuthState,
  type AuthStateListener,
} from '../../auth/client';
import { AuthProvider, type AuthState, useAuth } from '../../auth/provider';

jest.mock('../../api/account', () => ({
  provisionAccount: jest.fn(),
}));

jest.mock('../../auth/client', () => ({
  refreshCurrentUserEmailVerification: jest.fn(),
  refreshCurrentUserIdToken: jest.fn(),
  subscribeToAuthState: jest.fn(),
}));

const mockProvisionAccount = jest.mocked(provisionAccount);
const mockRefreshEmailVerification = jest.mocked(refreshCurrentUserEmailVerification);
const mockRefreshIdToken = jest.mocked(refreshCurrentUserIdToken);
const mockSubscribeToAuthState = jest.mocked(subscribeToAuthState);

const account: Account = {
  created_at: '2026-09-19T12:00:00Z',
  email: 'person@example.com',
  id: '019960a0-b400-7000-8000-000000000001',
  updated_at: '2026-09-19T12:00:00Z',
};

let authListener: AuthStateListener | undefined;
let observedAuthState: AuthState | undefined;
let unsubscribe: jest.Mock<void, []>;

beforeEach(() => {
  authListener = undefined;
  observedAuthState = undefined;
  unsubscribe = jest.fn();
  mockRefreshIdToken.mockResolvedValue('fresh-id-token');

  mockSubscribeToAuthState.mockImplementation((listener) => {
    authListener = listener;
    return unsubscribe;
  });
});

test('starts loading and becomes signed out when Firebase has no user', async () => {
  await renderProvider();

  expect(screen.getByText('loading')).toBeTruthy();

  await emitAuthUser(null);

  expect(screen.getByText('signedOut')).toBeTruthy();
  expect(mockProvisionAccount).not.toHaveBeenCalled();
});

test('requires verification without provisioning an unverified user', async () => {
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: false }));

  expect(screen.getByText('verificationRequired')).toBeTruthy();
  expect(mockProvisionAccount).not.toHaveBeenCalled();
});

test('provisions a verified user before entering the signed-in state', async () => {
  const provisioning = deferred<Account>();
  mockProvisionAccount.mockReturnValue(provisioning.promise);
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));

  expect(screen.getByText('loading')).toBeTruthy();
  await act(async () => provisioning.resolve(account));
  await waitFor(() => expect(screen.getByText('signedIn')).toBeTruthy());
  expect(mockRefreshIdToken).toHaveBeenCalledTimes(1);
  expect(mockProvisionAccount).toHaveBeenCalledTimes(1);
  expect(mockRefreshIdToken.mock.invocationCallOrder[0]).toBeLessThan(
    mockProvisionAccount.mock.invocationCallOrder[0],
  );
});

test('exposes an account-provisioning Error without swallowing it', async () => {
  mockProvisionAccount.mockRejectedValue(new Error('Backend unavailable.'));
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));

  await waitFor(() => expect(screen.getByText('error:Backend unavailable.')).toBeTruthy());
});

test('normalizes a non-Error provisioning failure', async () => {
  mockProvisionAccount.mockRejectedValue('unexpected failure');
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));

  await waitFor(() =>
    expect(
      screen.getByText('error:Account provisioning failed with a non-Error value.'),
    ).toBeTruthy(),
  );
});

test('keeps an unverified user blocked after a verification refresh', async () => {
  mockRefreshEmailVerification.mockResolvedValue(
    createFirebaseUser({ emailVerified: false }),
  );
  await renderProvider();
  await emitAuthUser(createFirebaseUser({ emailVerified: false }));

  const result = await checkEmailVerification();

  expect(result).toBe(false);
  expect(screen.getByText('verificationRequired')).toBeTruthy();
  expect(mockProvisionAccount).not.toHaveBeenCalled();
});

test('provisions the refreshed user after verification succeeds', async () => {
  const verifiedUser = createFirebaseUser({ emailVerified: true });
  mockRefreshEmailVerification.mockResolvedValue(verifiedUser);
  mockProvisionAccount.mockResolvedValue(account);
  await renderProvider();
  await emitAuthUser(createFirebaseUser({ emailVerified: false }));

  const result = await checkEmailVerification();

  expect(result).toBe(true);
  await waitFor(() => expect(screen.getByText('signedIn')).toBeTruthy());
  expect(mockProvisionAccount).toHaveBeenCalledTimes(1);
  expect(getObservedAuthState()).toMatchObject({ status: 'signedIn', user: verifiedUser });
});

test('does not restore a stale provisioning result after sign out', async () => {
  const provisioning = deferred<Account>();
  mockProvisionAccount.mockReturnValue(provisioning.promise);
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));
  await emitAuthUser(null);
  await act(async () => provisioning.resolve(account));

  expect(screen.getByText('signedOut')).toBeTruthy();
});

test('does not expose a stale provisioning failure after sign out', async () => {
  const provisioning = deferred<Account>();
  mockProvisionAccount.mockReturnValue(provisioning.promise);
  await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));
  await emitAuthUser(null);
  await act(async () => provisioning.reject(new Error('Stale failure.')));

  expect(screen.getByText('signedOut')).toBeTruthy();
});

test('ignores provisioning completion after the provider unmounts', async () => {
  const provisioning = deferred<Account>();
  mockProvisionAccount.mockReturnValue(provisioning.promise);
  const view = await renderProvider();

  await emitAuthUser(createFirebaseUser({ emailVerified: true }));
  await view.unmount();
  await act(async () => provisioning.resolve(account));

  expect(unsubscribe).toHaveBeenCalledTimes(1);
});

test('does not provision verification completed after sign out', async () => {
  const refresh = deferred<User>();
  mockRefreshEmailVerification.mockReturnValue(refresh.promise);
  await renderProvider();
  await emitAuthUser(createFirebaseUser({ emailVerified: false }));

  const authState = getObservedAuthState();
  if (authState.status !== 'verificationRequired') {
    throw new Error('Expected verificationRequired before refreshing email verification.');
  }

  const check = authState.checkEmailVerification();
  await emitAuthUser(null);
  await act(async () => refresh.resolve(createFirebaseUser({ emailVerified: true })));

  await expect(check).resolves.toBe(true);
  expect(screen.getByText('signedOut')).toBeTruthy();
  expect(mockProvisionAccount).not.toHaveBeenCalled();
});

test('unsubscribes from Firebase when the provider unmounts', async () => {
  const view = await renderProvider();

  await view.unmount();

  expect(unsubscribe).toHaveBeenCalledTimes(1);
});

test('rejects useAuth outside AuthProvider', async () => {
  await expect(render(<AuthProbe />)).rejects.toThrow(
    'useAuth must be called within AuthProvider.',
  );
});

function AuthProbe(): ReactElement {
  const authState = useAuth();

  useEffect(() => {
    observeAuthState(authState);
  }, [authState]);

  const label =
    authState.status === 'error'
      ? `${authState.status}:${authState.error.message}`
      : authState.status;

  return <Text>{label}</Text>;
}

function observeAuthState(authState: AuthState): void {
  observedAuthState = authState;
}

function renderProvider(): ReturnType<typeof render> {
  return render(
    <AuthProvider>
      <AuthProbe />
    </AuthProvider>,
  );
}

async function emitAuthUser(user: User | null): Promise<void> {
  const listener = authListener;

  if (listener === undefined) {
    throw new Error('The Firebase auth listener was not registered.');
  }

  await act(async () => listener(user));
}

async function checkEmailVerification(): Promise<boolean> {
  const authState = getObservedAuthState();

  if (authState.status !== 'verificationRequired') {
    throw new Error('Email verification can only be checked from verificationRequired.');
  }

  let result: boolean | undefined;

  await act(async () => {
    result = await authState.checkEmailVerification();
  });

  if (result === undefined) {
    throw new Error('Email verification did not return a result.');
  }

  return result;
}

function getObservedAuthState(): AuthState {
  if (observedAuthState === undefined) {
    throw new Error('AuthProvider has not rendered an auth state.');
  }

  return observedAuthState;
}

function createFirebaseUser({ emailVerified }: { emailVerified: boolean }): User {
  return {
    email: 'person@example.com',
    emailVerified,
    uid: 'firebase-user-123',
  } as User;
}

function deferred<T>(): {
  promise: Promise<T>;
  reject: (reason?: unknown) => void;
  resolve: (value: T) => void;
} {
  let rejectPromise: ((reason?: unknown) => void) | undefined;
  let resolvePromise: ((value: T) => void) | undefined;
  const promise = new Promise<T>((resolve, reject) => {
    rejectPromise = reject;
    resolvePromise = resolve;
  });

  if (rejectPromise === undefined || resolvePromise === undefined) {
    throw new Error('Deferred promise did not initialize.');
  }

  return { promise, reject: rejectPromise, resolve: resolvePromise };
}
