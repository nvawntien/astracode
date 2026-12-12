'use client';

import { createElement, useState } from 'react';
import type { NotificationCredentialSource, ScopedNotificationApi } from './api';
import type { NotificationInvalidationAdapter } from './types';
import { useNotificationInbox, type NotificationInboxController } from './useNotificationInbox';
import { getNotificationTemplate } from './templates';

export interface NotificationInboxProps {
  credentialSource: NotificationCredentialSource;
  api: ScopedNotificationApi;
  invalidationAdapter?: NotificationInvalidationAdapter;
}

const panelStyle = {
  width: '100%',
  maxWidth: 840,
  margin: '0 auto',
  padding: 'clamp(16px, 4vw, 32px)',
  boxSizing: 'border-box' as const,
  color: 'var(--text)',
};

const buttonStyle = {
  minHeight: 40,
  padding: '8px 14px',
  border: '1px solid var(--border2)',
  borderRadius: 8,
  background: 'var(--surface)',
  color: 'var(--text)',
  font: 'inherit',
  cursor: 'pointer',
};

export function Inbox({ credentialSource, api, invalidationAdapter }: NotificationInboxProps) {
  const inbox = useNotificationInbox({ credentialSource, api, invalidationAdapter });
  return createElement('main', null, createElement(InboxView, { inbox }));
}

/** Compose the existing inbox with the shell's single scope-bound controller. */
export function InboxView({ inbox }: { inbox: NotificationInboxController }) {
  const { state } = inbox;
  const [paginationRequest, setPaginationRequest] = useState<{ scope: object | null } | null>(null);
  const loadingMore = paginationRequest !== null && paginationRequest.scope === state.scopeKey;
  const canLoadMore = state.page < state.totalPages;

  const refresh = () => void inbox.refresh();
  const loadMore = async () => {
    if (loadingMore || !canLoadMore) return;
    const request = { scope: state.scopeKey };
    setPaginationRequest(request);
    try {
      await inbox.loadPage(state.page + 1, true);
    } finally {
      setPaginationRequest((current) => (current === request ? null : current));
    }
  };

  return createElement(
    'section',
    { style: panelStyle, 'aria-labelledby': 'notification-inbox-title' },
    createElement(
      'header',
      {
        style: {
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 16,
          flexWrap: 'wrap' as const,
          marginBottom: 20,
        },
      },
      createElement(
        'div',
        null,
        createElement(
          'h1',
          { id: 'notification-inbox-title', style: { margin: 0, fontSize: '1.6rem' } },
          'Notifications',
        ),
        state.unreadCount !== null
          ? createElement(
              'p',
              { style: { margin: '4px 0 0', color: 'var(--text2)' } },
              `${state.unreadCount} unread`,
            )
          : null,
      ),
      createElement(
        'button',
        {
          type: 'button',
          style: buttonStyle,
          onClick: refresh,
          'aria-label': 'Refresh notifications',
        },
        'Refresh',
      ),
    ),
    state.status === 'loading'
      ? createElement(
          'section',
          { role: 'status', 'aria-live': 'polite', 'aria-busy': true, style: surfaceStyle },
          createElement('p', { style: { margin: 0 } }, 'Loading notifications…'),
        )
      : null,
    state.status === 'idle'
      ? createElement(
          'section',
          { role: 'status', style: surfaceStyle },
          'Sign in to view notifications.',
        )
      : null,
    state.status === 'empty'
      ? createElement(
          'section',
          { style: surfaceStyle, 'aria-live': 'polite' },
          createElement('h2', { style: { marginTop: 0 } }, 'You’re all caught up'),
          createElement(
            'p',
            { style: { marginBottom: 0, color: 'var(--text2)' } },
            'New notifications will appear here.',
          ),
        )
      : null,
    state.error
      ? createElement(Feedback, {
          title:
            state.error.kind === 'unavailable' || state.error.kind === 'network'
              ? 'Notifications are temporarily unavailable'
              : 'Could not load notifications',
          message:
            state.error.kind === 'unavailable' || state.error.kind === 'network'
              ? 'Check your connection and try again.'
              : 'Try again. Your previously loaded notifications are kept when available.',
          onRetry: refresh,
        })
      : null,
    state.conflictError
      ? createElement(
          'p',
          { role: 'alert', style: { color: 'var(--error)' } },
          'Notifications changed while loading. Refresh to sync the latest version.',
        )
      : null,
    state.status === 'populated' ||
      (state.status === 'error' && state.items.length > 0) ||
      (state.status === 'unavailable' && state.items.length > 0)
      ? createElement(
          'section',
          {
            'aria-label': 'Notification list',
            'aria-busy': loadingMore,
            style: { display: 'grid', gap: 12 },
          },
          ...state.items.map((notification) => {
            const content = getNotificationTemplate(notification);
            const isRead = notification.read_at !== null;
            const isPending = state.pendingReadIds[notification.id] === true;
            return createElement(
              'article',
              {
                key: notification.id,
                style: {
                  ...surfaceStyle,
                  borderInlineStart: `4px solid ${isRead ? 'var(--border2)' : 'var(--accent)'}`,
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'flex-start',
                  gap: 16,
                  flexWrap: 'wrap' as const,
                },
                'aria-label': `${content.title}, ${isRead ? 'read' : 'unread'}`,
              },
              createElement(
                'div',
                { style: { minWidth: 0, flex: '1 1 260px' } },
                createElement(
                  'h2',
                  { style: { margin: '0 0 4px', fontSize: '1rem' } },
                  content.title,
                ),
                createElement(
                  'p',
                  { style: { margin: '0 0 8px', color: 'var(--text2)' } },
                  content.description,
                ),
                createElement(
                  'time',
                  {
                    dateTime: notification.created_at,
                    style: { color: 'var(--text3)', fontSize: '.875rem' },
                  },
                  formatCreatedAt(notification.created_at),
                ),
                content.href
                  ? createElement(
                      'p',
                      { style: { margin: '8px 0 0' } },
                      createElement('a', { href: content.href }, 'View contests'),
                    )
                  : null,
              ),
              !isRead
                ? createElement(
                    'button',
                    {
                      type: 'button',
                      style: buttonStyle,
                      disabled: isPending,
                      'aria-label': isPending
                        ? `Marking ${content.title} as read`
                        : `Mark ${content.title} as read`,
                      'aria-busy': isPending,
                      onClick: () => void inbox.markRead(notification.id),
                    },
                    isPending ? 'Marking…' : 'Mark as read',
                  )
                : createElement(
                    'span',
                    {
                      'aria-label': 'Read',
                      style: { color: 'var(--text3)', whiteSpace: 'nowrap' },
                    },
                    'Read',
                  ),
            );
          }),
          canLoadMore
            ? createElement(
                'div',
                { style: { display: 'flex', justifyContent: 'center', paddingTop: 8 } },
                createElement(
                  'button',
                  {
                    type: 'button',
                    style: buttonStyle,
                    disabled: loadingMore,
                    onClick: () => void loadMore(),
                    'aria-busy': loadingMore,
                  },
                  loadingMore ? 'Loading more…' : 'Load more',
                ),
              )
            : null,
        )
      : null,
  );
}

function Feedback({
  title,
  message,
  onRetry,
}: {
  title: string;
  message: string;
  onRetry: () => void;
}) {
  return createElement(
    'section',
    { role: 'alert', style: { ...surfaceStyle, marginBottom: 16 } },
    createElement('h2', { style: { margin: '0 0 4px', fontSize: '1rem' } }, title),
    createElement('p', { style: { margin: '0 0 12px', color: 'var(--text2)' } }, message),
    createElement('button', { type: 'button', style: buttonStyle, onClick: onRetry }, 'Retry'),
  );
}

function formatCreatedAt(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return 'Date unavailable';
  return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(
    date,
  );
}

const surfaceStyle = {
  padding: '16px',
  border: '1px solid var(--border)',
  borderRadius: 12,
  background: 'var(--surface)',
  boxShadow: 'var(--shadow)',
};
