'use client';

import type { ContentTrack } from '@/lib/types';

export function TrackFilter({ value, onChange }: {
  value: ContentTrack | '';
  onChange: (value: ContentTrack | '') => void;
}) {
  return (
    <label style={{ display: 'grid', gap: 6, fontSize: 12 }}>
      Track
      <select aria-label="Filter by track" value={value}
        onChange={(event) => onChange(event.target.value as ContentTrack | '')}>
        <option value="">All available tracks</option>
        <option value="dsa">DSA</option>
        <option value="beyond-leetcode">Beyond LeetCode</option>
      </select>
    </label>
  );
}
