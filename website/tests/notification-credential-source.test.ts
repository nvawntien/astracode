// @vitest-environment jsdom
import { act, createElement } from 'react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { AuthProvider, useAuth } from '../src/components/AuthProvider';
import { apiRequest, authApi, ApiError } from '../src/lib/api';
import type { Me } from '../src/lib/types';
import { deferred, renderReact } from './helpers/react-dom';

const key = 'astracode.auth.credential-epoch.v1';
const a = { id: 'scope-a', username: 'scope-a', role: 'user' } as Me;
const b = { ...a, id: 'scope-b' };
const login = { identifier: 'fixture', password: 'synthetic' };
type Call = ReturnType<typeof deferred<Response>> & { path: string; settled: boolean };
let calls: Call[] = [];
let auth: ReturnType<typeof useAuth>;
let view: Awaited<ReturnType<typeof renderReact>> | undefined;
let lockTail: Promise<unknown>;
let locks: { request: ReturnType<typeof vi.fn> };
function Consumer() {
  auth = useAuth();
  return null;
}
const requests = (path: string) => calls.filter((c) => c.path === '/api/v1/' + path);
async function mount() {
  view = await renderReact(createElement(AuthProvider, null, createElement(Consumer)));
}
async function reply(call: Call, body: unknown = null, status = 200) {
  call.settled = true;
  await act(async () => call.resolve(Response.json({ data: body }, { status })));
}
async function start<T>(operation: () => Promise<T>) {
  let done!: Promise<T>;
  await act(async () => {
    done = operation();
    void done.catch(() => {});
  });
  return { done };
}
async function signedIn() {
  await mount();
  await reply(requests('me')[0], a);
  return auth.notificationCredentials;
}
function foreign(phase: 'changing' | 'settled', nonce = crypto.randomUUID(), dispatch = true) {
  const value = JSON.stringify({ nonce, phase });
  window.localStorage.setItem(key, value);
  if (dispatch) window.dispatchEvent(new StorageEvent('storage', { key, newValue: value }));
  return nonce;
}
beforeEach(() => {
  vi.stubGlobal('IS_REACT_ACT_ENVIRONMENT', true);
  vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] });
  const native = (globalThis as typeof globalThis & { jsdom: { window: Window } }).jsdom.window;
  vi.stubGlobal('localStorage', native.localStorage);
  window.localStorage.clear();
  vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('visible');
  vi.spyOn(document, 'hasFocus').mockReturnValue(true);
  lockTail = Promise.resolve();
  locks = {
    request: vi.fn(
      (
        _name: string,
        optionsOrRun: { signal?: AbortSignal } | (() => unknown),
        callback?: () => unknown,
      ) => {
        const run = typeof optionsOrRun === 'function' ? optionsOrRun : callback!;
        const next = lockTail.then(run);
        lockTail = next.catch(() => {});
        return next;
      },
    ),
  };
  vi.stubGlobal('navigator', { locks });
  calls = [];
  vi.stubGlobal(
    'fetch',
    vi.fn((url: string) => {
      const call = {
        ...deferred<Response>(),
        path: new URL(url, 'http://localhost').pathname,
        settled: false,
      };
      calls.push(call);
      return call.promise;
    }),
  );
});
afterEach(async () => {
  await view?.unmount();
  view = undefined;
  await act(async () => {
    for (const c of calls)
      if (!c.settled) {
        c.settled = true;
        c.resolve(Response.json({}, { status: 503 }));
      }
  });
  await vi.advanceTimersByTimeAsync(0);
  vi.useRealTimers();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

it('exposes a stable empty opaque object only after reconciled identity; rejects foreign/null tokens', async () => {
  await mount();
  const source = auth.notificationCredentials;
  expect(source.capture()).toBeNull();
  await reply(requests('me')[0], a);
  expect(source.capture()).toBeNull(); // bootstrap render remains retired
  const current = auth.notificationCredentials;
  const scope = current.capture()!;
  expect(scope).not.toBeNull();
  expect(Object.keys(scope)).toEqual([]);
  expect(current.capture()).toBe(scope);
  expect(current.isCurrent(scope)).toBe(true);
  expect(source.isCurrent({})).toBe(false);
  expect(source.isCurrent(null as unknown as object)).toBe(false);
  expect(Object.keys(JSON.parse(window.localStorage.getItem(key)!)).sort()).toEqual([
    'nonce',
    'phase',
  ]);
});

it('initializes missing coordination only while holding the shared writer lock', async () => {
  const gate = deferred<void>();
  locks.request.mockImplementationOnce(
    (_name: string, options: { signal?: AbortSignal }, run: () => unknown) => {
      expect(options.signal).toBeInstanceOf(AbortSignal);
      return gate.promise.then(run);
    },
  );
  await mount();
  expect(window.localStorage.getItem(key)).toBeNull();
  expect(requests('me')).toHaveLength(0);
  expect(auth.notificationCredentials.capture()).toBeNull();
  await act(async () => gate.resolve());
  expect(JSON.parse(window.localStorage.getItem(key)!).phase).toBe('settled');
  await reply(requests('me')[0], a);
  expect(auth.notificationCredentials.capture()).not.toBeNull();
});

it('retires synchronously before same-user login and publishes a distinct scope', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  let retired = false;
  const unsubscribe = source.subscribe(() => {
    retired = !source.isCurrent(old);
  });
  const result = await start(() => auth.login(login));
  expect(retired).toBe(true);
  expect(source.isCurrent(old)).toBe(false);
  await reply(requests('auth/login')[0]);
  await reply(requests('me').at(-1)!, a);
  await result.done;
  expect(source.capture()).toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBe(old);
  unsubscribe();
  unsubscribe();
});

it('does not replay a Notification request through its own cookie refresh', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const result = await start(() =>
    apiRequest('/api/v1/notifications', { canRetry: () => source.isCurrent(old) }),
  );
  await reply(requests('notifications')[0], null, 401);
  expect(source.isCurrent(old)).toBe(false);
  await reply(requests('auth/refresh-token')[0]);
  await expect(result.done).rejects.toBeInstanceOf(ApiError);
  expect(requests('notifications')).toHaveLength(1);
  expect(source.capture()).toBeNull();
  await reply(requests('me').at(-1)!, a);
  expect(source.capture()).toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBe(old);
});

it('rejects stale success/error guards before React has received an external storage event', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const result = await start(() =>
    apiRequest('/api/v1/notifications', { canRetry: () => source.isCurrent(old) }),
  );
  const nonce = foreign('changing', undefined, false);
  expect(source.isCurrent(old)).toBe(false);
  expect(source.capture()).toBeNull();
  await reply(requests('notifications')[0], { version: '999' });
  await result.done;
  expect(source.isCurrent(old)).toBe(false); // feature must discard the response
  await act(async () => foreign('settled', nonce));
  await reply(requests('me').at(-1)!, b);
  expect(auth.user?.id).toBe(b.id);
  expect(source.capture()).toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBeNull();
  expect(source.isCurrent(old)).toBe(false);
});

it('keeps logout and failed-login recovery compatible while retiring the old credential', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const failed = await start(() => auth.login(login));
  await reply(requests('auth/login')[0], null, 401);
  await reply(requests('me').at(-1)!, a);
  await expect(failed.done).rejects.toMatchObject({ httpStatus: 401 });
  expect(source.isCurrent(old)).toBe(false);
  expect(source.capture()).toBeNull();
  const current = auth.notificationCredentials.capture()!;
  const out = await start(auth.logout);
  expect(source.isCurrent(current)).toBe(false);
  await reply(requests('auth/logout')[0]);
  await out.done;
  expect(source.capture()).toBeNull();
  expect(auth.user).toBeNull();
});

it('retires role changes until authoritative reconciliation and rejects a retained source on unmount', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  await act(async () => auth.setUser({ ...a, role: 'moderator' }));
  expect(source.isCurrent(old)).toBe(false);
  expect(source.capture()).toBeNull();
  await reply(requests('me').at(-1)!, { ...a, role: 'moderator' });
  const next = auth.notificationCredentials.capture()!;
  expect(next).not.toBeNull();
  await view!.unmount();
  expect(source.isCurrent(next)).toBe(false);
  expect(source.capture()).toBeNull();
});

it('requires fresh identity after blur/focus and page restore even for the same user', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  await act(async () => window.dispatchEvent(new Event('blur')));
  expect(source.isCurrent(old)).toBe(false);
  await act(async () => window.dispatchEvent(new Event('focus')));
  expect(source.capture()).toBeNull();
  await reply(requests('me').at(-1)!, a);
  const afterFocus = auth.notificationCredentials.capture()!;
  expect(afterFocus).not.toBe(old);
  await act(async () => window.dispatchEvent(new Event('pagehide')));
  expect(source.isCurrent(afterFocus)).toBe(false);
  await act(async () => window.dispatchEvent(new Event('pageshow')));
  await reply(requests('me').at(-1)!, a);
  expect(auth.notificationCredentials.capture()).not.toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBe(afterFocus);
});

it('preserves Auth while failing closed without Web Locks or readable coordination storage', async () => {
  vi.stubGlobal('navigator', {});
  const source = await signedIn();
  expect(auth.user).toEqual(a);
  expect(source.capture()).toBeNull();
  const next = await start(() => auth.login(login));
  await reply(requests('auth/login')[0]);
  await reply(requests('me').at(-1)!, b);
  await next.done;
  expect(auth.user).toEqual(b);
  expect(source.capture()).toBeNull();
});

it('fails closed on malformed or inaccessible coordination and does not replace authority from a hint', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  window.localStorage.setItem(key, '{invalid');
  expect(source.isCurrent(old)).toBe(false);
  expect(source.capture()).toBeNull();
  const spy = vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
    throw new Error('denied');
  });
  expect(source.capture()).toBeNull();
  spy.mockRestore();
});

it('serializes two API realms with one Web Lock and does not overlap cookie writers', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const first = await start(() => authApi.login(login));
  vi.resetModules();
  const peer = await import('../src/lib/api');
  const second = await start(peer.authApi.logout);
  expect(requests('auth/logout')).toHaveLength(0);
  expect(source.isCurrent(old)).toBe(false);
  await reply(requests('auth/login')[0]);
  await first.done;
  expect(requests('auth/logout')).toHaveLength(1);
  await reply(requests('auth/logout')[0]);
  await second.done;
  expect(locks.request.mock.calls.length).toBeGreaterThanOrEqual(2);
});

it('retires before logout-all and preserves its one refresh/retry outside the writer lock', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const out = await start(authApi.logoutAll);
  expect(source.isCurrent(old)).toBe(false);
  await reply(requests('auth/logout-all')[0], null, 401);
  await reply(requests('auth/refresh-token')[0]);
  expect(requests('auth/logout-all')).toHaveLength(2);
  await reply(requests('auth/logout-all')[1]);
  await out.done;
  expect(source.isCurrent(old)).toBe(false);
});

it('does not grant a scope from an obsolete /me reply across a foreign writer', async () => {
  await mount();
  const source = auth.notificationCredentials;
  const nonce = foreign('changing', undefined, false);
  await reply(requests('me')[0], a);
  expect(source.capture()).toBeNull();
  await act(async () => foreign('settled', nonce));
  await reply(requests('me').at(-1)!, b);
  expect(source.capture()).toBeNull();
  expect(auth.notificationCredentials.capture()).not.toBeNull();
  expect(auth.user?.id).toBe(b.id);
});

it('fails closed on write-denied coordination while leaving Auth login usable', async () => {
  const source = await signedIn(),
    old = source.capture()!;
  const denied = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
    throw new Error('denied');
  });
  const next = await start(() => auth.login(login));
  expect(source.isCurrent(old)).toBe(false);
  await reply(requests('auth/login')[0]);
  await reply(requests('me').at(-1)!, b);
  await next.done;
  expect(auth.user).toEqual(b);
  expect(source.capture()).toBeNull();
  denied.mockRestore();
});

it('passes cancellation to queued reconciliation and starts no identity request after unmount', async () => {
  foreign('changing');
  const pending = deferred<void>();
  locks.request.mockImplementationOnce(() => pending.promise);
  await mount();
  const signal = locks.request.mock.calls[0][1].signal as AbortSignal;
  expect(signal.aborted).toBe(false);
  expect(requests('me')).toHaveLength(0);
  const source = auth.notificationCredentials;
  await view!.unmount();
  expect(signal.aborted).toBe(true);
  await act(async () => pending.reject(new DOMException('aborted', 'AbortError')));
  expect(requests('me')).toHaveLength(0);
  expect(source.capture()).toBeNull();
});

it('ignores a retained profile setter from the previous owner without changing the new scope', async () => {
  const source = await signedIn();
  const stale = auth.setUser;
  const result = await start(() => auth.login(login));
  await reply(requests('auth/login')[0]);
  await reply(requests('me').at(-1)!, b);
  await result.done;
  expect(source.capture()).toBeNull();
  const currentSource = auth.notificationCredentials;
  const current = currentSource.capture()!;
  await act(async () => stale({ ...a, role: 'moderator' }));
  expect(currentSource.isCurrent(current)).toBe(true);
  expect(source.isCurrent(current)).toBe(false);
  expect(auth.user).toEqual(b);
});

it('does not publish a scope for unsupported or malformed successful identity data', async () => {
  await mount();
  await reply(requests('me')[0], { ...a, role: 'unsupported' });
  expect(auth.notificationCredentials.capture()).toBeNull();
  const next = await start(auth.refresh);
  await reply(requests('me').at(-1)!, {});
  await next.done;
  expect(auth.notificationCredentials.capture()).toBeNull();
});
