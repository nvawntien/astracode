// @vitest-environment jsdom

import { act, createElement } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { QuizPractice } from '../src/features/quizzes/QuizPractice';
import {
  quizApi,
  type QuizAnswer,
  type QuizDetail,
  type QuizResult,
} from '../src/features/quizzes/api';
import { ApiError } from '../src/lib/api';
import { deferred, renderReact } from './helpers/react-dom';

const quizID = '11111111-1111-4111-8111-111111111111';
const revisionID = '22222222-2222-4222-8222-222222222222';
const detail: QuizDetail = {
  quiz_id: quizID,
  revision_id: revisionID,
  track: 'dsa',
  question: 'Which operation uses a stack?',
  options: ['Breadth first search', 'Depth first search', 'Sorting', 'Hashing'],
};
const feedback = (answer: QuizAnswer): QuizResult => ({
  ...answer,
  quiz_id: quizID,
  correct: answer.selected_option === 2,
  correct_option: 2,
  explanation: 'Depth first search keeps its pending path in a stack.',
});
let view: Awaited<ReturnType<typeof renderReact>> | undefined;

afterEach(async () => {
  await view?.unmount();
  view = undefined;
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

async function chooseAndSubmit() {
  await act(async () =>
    document.querySelectorAll<HTMLInputElement>('input[type="radio"]')[1].click(),
  );
  await act(async () => document.querySelector<HTMLButtonElement>('button')!.click());
}

describe('Quiz practice', () => {
  it('shows no answer key or explanation until the committed server result', async () => {
    vi.spyOn(quizApi, 'read').mockResolvedValue(detail);
    const pending = deferred<QuizResult>();
    const answer = vi.spyOn(quizApi, 'answer').mockReturnValue(pending.promise);
    view = await renderReact(createElement(QuizPractice, { quizId: quizID }));
    expect(document.body.textContent).not.toContain('Correct answer:');
    expect(document.body.textContent).not.toContain('pending path');
    await chooseAndSubmit();
    expect(document.body.textContent).toContain('Checking answer');
    expect(document.body.textContent).not.toContain('pending path');
    await act(async () => pending.resolve(feedback(answer.mock.calls[0][1])));
    expect(document.body.textContent).toContain('Correct answer: Depth first search');
    expect(document.body.textContent).toContain('pending path');
  });

  it('retries the same immutable attempt after an uncertain response and locks its selection', async () => {
    vi.spyOn(quizApi, 'read').mockResolvedValue(detail);
    const answer = vi
      .spyOn(quizApi, 'answer')
      .mockRejectedValueOnce(new ApiError('private server error', 503, 50300))
      .mockImplementationOnce(async (_id, value) => feedback(value));
    view = await renderReact(createElement(QuizPractice, { quizId: quizID }));
    await chooseAndSubmit();
    expect(document.body.textContent).toContain('could not be confirmed');
    expect(document.body.textContent).not.toContain('private server error');
    expect(document.querySelector('fieldset')?.disabled).toBe(true);
    await act(async () => document.querySelector<HTMLButtonElement>('button')!.click());
    expect(answer.mock.calls[1][1]).toEqual(answer.mock.calls[0][1]);
    expect(answer.mock.calls[1][1].selected_option).toBe(2);
    expect(document.body.textContent).toContain('Correct answer:');
  });

  it('blocks duplicate submits and discards an answer from a navigated-away quiz', async () => {
    vi.spyOn(quizApi, 'read')
      .mockResolvedValueOnce(detail)
      .mockResolvedValueOnce({
        ...detail,
        quiz_id: '33333333-3333-4333-8333-333333333333',
        question: 'A different quiz',
      });
    const pending = deferred<QuizResult>();
    const answer = vi.spyOn(quizApi, 'answer').mockReturnValue(pending.promise);
    view = await renderReact(createElement(QuizPractice, { quizId: quizID }));
    await act(async () => document.querySelectorAll<HTMLInputElement>('input')[1].click());
    await act(async () => {
      const button = document.querySelector<HTMLButtonElement>('button')!;
      button.click();
      button.click();
    });
    expect(answer).toHaveBeenCalledTimes(1);
    await view.rerender(
      createElement(QuizPractice, { quizId: '33333333-3333-4333-8333-333333333333' }),
    );
    await act(async () => pending.resolve(feedback(answer.mock.calls[0][1])));
    expect(document.body.textContent).toContain('A different quiz');
    expect(document.body.textContent).not.toContain('Correct answer:');
    expect(document.body.textContent).not.toContain('pending path');
  });

  it('uses a safe unavailable state without a fabricated quiz', async () => {
    vi.spyOn(quizApi, 'read').mockRejectedValue(new Error('private database details'));
    view = await renderReact(createElement(QuizPractice, { quizId: quizID }));
    expect(document.querySelector('[role="alert"]')?.textContent).toContain('could not be loaded');
    expect(document.body.textContent).not.toContain('private database details');
    expect(document.querySelector('input')).toBeNull();
  });
});

describe('Quiz API projections', () => {
  it('drops unexpected answer fields from detail and rejects miscorrelated grading', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValueOnce(
          new Response(
            JSON.stringify({
              status: 'success',
              code: 20003,
              data: { ...detail, correct_option: 2, explanation: 'private before answer' },
            }),
            { status: 200, headers: { 'Content-Type': 'application/json' } },
          ),
        ),
    );
    const read = await quizApi.read(quizID);
    expect(read).not.toHaveProperty('correct_option');
    expect(read).not.toHaveProperty('explanation');
    const answer: QuizAnswer = {
      quiz_attempt_id: '44444444-4444-4444-8444-444444444444',
      revision_id: revisionID,
      selected_option: 2,
    };
    vi.mocked(fetch).mockResolvedValueOnce(
      new Response(
        JSON.stringify({
          status: 'success',
          code: 20000,
          data: { ...feedback(answer), revision_id: quizID },
        }),
        { status: 200 },
      ),
    );
    await expect(quizApi.answer(quizID, answer)).rejects.toMatchObject({ httpStatus: 503 });
  });
});
