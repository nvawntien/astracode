import { afterEach, expect, it, vi } from 'vitest';
import { authApi } from '../src/lib/api';
import { deferred } from './helpers/react-dom';

afterEach(() => vi.unstubAllGlobals());

it('finishes checkout cookie writes before dispatching a newer logout and login', async () => {
  const calls: { path: string; response: ReturnType<typeof deferred<Response>> }[] = [];
  vi.stubGlobal(
    'fetch',
    vi.fn((path: string) => {
      const response = deferred<Response>();
      calls.push({ path, response });
      return response.promise;
    }),
  );
  const checkout = authApi.mockCheckout<{ membership: unknown }>(
    '12345678-1234-4234-8234-123456789abc',
  );
  const logout = authApi.logout();
  const login = authApi.login({
    identifier: 'synthetic-user',
    password: 'synthetic-test-password',
  });
  expect(calls.map((c) => c.path)).toEqual(['/api/v1/me/membership/checkout']);
  calls[0].response.resolve(Response.json({ data: { membership: null } }));
  await checkout;
  await vi.waitFor(() => expect(calls).toHaveLength(2));
  expect(calls[1].path).toBe('/api/v1/auth/logout');
  calls[1].response.resolve(Response.json({ data: null }));
  await logout;
  await vi.waitFor(() => expect(calls).toHaveLength(3));
  expect(calls[2].path).toBe('/api/v1/auth/login');
  calls[2].response.resolve(Response.json({ data: null }));
  await login;
});
