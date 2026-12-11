import { apiRequest, authApi } from '@/lib/api';

export interface Membership {
  user_id: string;
  premium_until: string | null;
  active: boolean;
}

export interface CheckoutResult {
  membership: Membership;
  credentials: {
    access_token: string;
    access_expire: number;
    refresh_token: string;
    refresh_expire: number;
  };
}

export const membershipApi = {
  me: (signal?: AbortSignal) => apiRequest<Membership>('/api/v1/me/membership', { signal }),
  checkout: (requestId: string, signal?: AbortSignal) =>
    authApi.mockCheckout<CheckoutResult>(requestId, signal),
  lookup: (userId: string, signal?: AbortSignal) =>
    apiRequest<Membership>(`/api/v1/admin/users/${encodeURIComponent(userId)}/membership`, {
      signal,
    }),
  change: (userId: string, action: 'grant' | 'revoke', requestId: string, signal?: AbortSignal) =>
    apiRequest<Membership>(`/api/v1/admin/users/${encodeURIComponent(userId)}/membership`, {
      method: action === 'grant' ? 'POST' : 'DELETE',
      body: { request_id: requestId },
      noRetry: true,
      signal,
    }),
};
