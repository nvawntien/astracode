import type { AdminProblemDetail } from '@/lib/types';
import { adminCard } from './AdminStates';

// Uses only the independently authorized staff detail response. No judging links.
export function ProblemInspection({ problem }: { problem: AdminProblemDetail }) {
  return (
    <section aria-label="Problem inspection" style={{ ...adminCard, padding: 20 }}>
      <h2>{problem.title}</h2>
      <p>Beyond LeetCode · Inspection only</p>
      <p style={{ whiteSpace: 'pre-wrap' }}>{problem.description}</p>
      <h3>Input format</h3><p>{problem.input_format}</p>
      <h3>Output format</h3><p>{problem.output_format}</p>
      <h3>Examples</h3>
      {(problem.examples ?? []).map((example, index) => (
        <pre key={index}>{`${example.input}\n${example.expected_output}\n${example.explanation ?? ''}`}</pre>
      ))}
      <h3>Constraints</h3><ul>{problem.constraints.map((text, index) => <li key={index}>{text}</li>)}</ul>
      <h3>Hints</h3><ul>{problem.hints.map((text, index) => <li key={index}>{text}</li>)}</ul>
      <p>Testcase package: {problem.testcase.has_testcase ? `${problem.testcase.test_count ?? 0} cases` : 'None'}</p>
    </section>
  );
}
