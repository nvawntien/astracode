'use client';

import { useParams } from 'next/navigation';
import { AppShell, PageHeading } from '@/components/AppShell';
import { ContestResults } from '@/features/contests/ContestResults';

export default function StandingsPage() {
  const { id } = useParams<{ id: string }>();
  return (
    <AppShell>
      <PageHeading title="Contest standings" subtitle="Solved problems and penalty time" />
      <ContestResults id={id} />
    </AppShell>
  );
}
