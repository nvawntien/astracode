import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { checkConsumer, checkProducer, examples, registry, wireValueBytes } from './contract.mjs';

const fixture = (name) => {
  const record = examples.find((item) => item.name === name);
  assert.ok(record, 'missing fixture: ' + name);
  return structuredClone(record);
};
const judge = 'submission-judged';
const denied = 'moderation-problem-rejected';
const reminder = 'reminder-first';

test('registry and examples cover the twelve reviewed types', () => {
  assert.equal(Object.keys(registry.events).length, 12);
  assert.deepEqual(new Set(examples.map(({ event }) => event.type)), new Set(Object.keys(registry.events)));
  assert.equal(new Set(examples.map(({ name }) => name)).size, examples.length);
  assert.equal(new Set(examples.map(({ event }) => event.id)).size, examples.length);
  const route = registry.events['astracode.quiz.answered.v1'];
  assert.equal(route.producer, 'problem');
  assert.deepEqual(registry.producers[route.producer], {
    source: 'astracode/problem-service', topic: 'astracode.problem.events',
  });
  assert.equal(registry.kafkaKey, 'subject');
  for (const [type, { schema, subjectField, correlation }] of Object.entries(registry.events)) {
    assert.equal(schema, type + '.json');
    assert.ok(subjectField);
    assert.ok(['by-origin', 'scheduled-only'].includes(correlation));
  }
});

for (const { name } of examples) {
  test('accepted by producer and consumer: ' + name, () => {
    assert.equal(checkConsumer(fixture(name)), 'accepted');
    assert.equal(checkProducer(fixture(name)), 'accepted');
  });
}

test('all reviewed terminal verdicts keep submission and attempt provenance', () => {
  const reviewed = [
    'accepted', 'wrong_answer', 'time_limit_exceeded', 'memory_limit_exceeded',
    'output_limit_exceeded', 'runtime_error', 'compilation_error', 'system_error',
  ];
  const { properties, required } = JSON.parse(readFileSync(
    new URL('../astracode.submission.judged.v1.json', import.meta.url), 'utf8',
  ));
  assert.deepEqual(new Set(properties.verdict.enum), new Set(reviewed));
  for (const field of ['attempt_id', 'submitted_at', 'verdict']) assert.ok(required.includes(field));
  for (const verdict of reviewed) {
    const record = fixture(judge);
    record.event.data.verdict = verdict;
    assert.equal(checkProducer(record), 'accepted', verdict);
  }
});

test('moderation fixtures cover all six outcome and content combinations', () => {
  for (const kind of ['problem', 'quiz']) {
    for (const outcome of ['approved', 'changes_requested', 'rejected']) {
      const record = fixture('moderation-' + kind + '-' + outcome.replaceAll('_', '-'));
      assert.equal(record.event.data.decision, outcome);
      assert.equal(record.event.data.content_kind, kind);
      if (outcome === 'rejected') assert.ok(record.event.data.reason_category);
      else assert.ok(!Object.hasOwn(record.event.data, 'reason_category'));
    }
  }
});
for (const kind of ['problem', 'quiz']) {
  test('failed ' + kind + ' pre-check identifies the author, content and review', () => {
    const record = fixture('pre-check-' + kind + '-failed');
    const { data } = record.event;
    assert.deepEqual(Object.keys(data).sort(), ['content_id', 'content_kind', 'outcome', 'review_id', 'user_id']);
    assert.equal(data.outcome, 'failed');
    assert.equal(data.content_kind, kind);
    assert.equal(typeof data.content_id, kind === 'problem' ? 'number' : 'string');
    assert.equal(record.event.subject, String(data.content_id));
    assert.equal(record.key, record.event.subject);
    for (const field of ['user_id', 'review_id', 'content_kind', 'content_id', 'outcome']) {
      const incomplete = structuredClone(record);
      delete incomplete.event.data[field];
      assert.equal(checkProducer(incomplete), 'invalid-payload', field);
    }
    data.content_id = kind === 'problem' ? data.review_id : 19;
    assert.equal(checkProducer(record), 'invalid-payload');
  });
}

test('entitlement fixtures cover grant, extension, and revocation', () => {
  for (const change of ['granted', 'extended', 'revoked']) {
    const record = fixture('entitlement-' + change);
    assert.equal(record.event.data.change, change);
    assert.equal(Object.hasOwn(record.event.data, 'premium_until'), change !== 'revoked');
  }
});

const shapeNegatives = [
  ['problem rejection without reason category', denied, (x) => { delete x.event.data.reason_category; }, 'invalid-payload'],
  ['quiz rejection without reason category', 'moderation-quiz-rejected', (x) => { delete x.event.data.reason_category; }, 'invalid-payload'],
  ['missing required attempt', judge, (x) => { delete x.event.data.attempt_id; }, 'invalid-payload'],
  ['missing required submitted_at', judge, (x) => { delete x.event.data.submitted_at; }, 'invalid-payload'],
  ['wrong Boolean field type', 'quiz-answered', (x) => { x.event.data.correct = 'true'; }, 'invalid-payload'],
  ['invalid event UUID', judge, (x) => { x.event.id = 'invalid'; }, 'invalid-envelope'],
  ['invalid attempt UUID', judge, (x) => { x.event.data.attempt_id = 'not-a-uuid'; }, 'invalid-payload'],
  ['invalid envelope calendar date', judge, (x) => { x.event.time = '2026-02-30T12:00:00Z'; }, 'invalid-envelope'],
  ['invalid payload calendar date', reminder, (x) => { x.event.data.starts_at = '2026-02-30T12:00:00Z'; }, 'invalid-payload'],
  ['payload timestamp without UTC Z', judge, (x) => { x.event.data.submitted_at = '2026-12-06T02:01:00+00:00'; }, 'invalid-payload'],
  ['numeric ID zero', judge, (x) => { x.event.data.submission_id = 0; }, 'invalid-payload'],
  ['numeric ID negative', judge, (x) => { x.event.data.problem_id = -1; }, 'invalid-payload'],
  ['numeric ID fractional', judge, (x) => { x.event.data.submission_id = 3.5; }, 'invalid-payload'],
  ['numeric ID string', judge, (x) => { x.event.data.problem_id = '17'; }, 'invalid-payload'],
  ['quiz with a numeric moderation ID', 'moderation-quiz-rejected', (x) => { x.event.data.content_id = 17; }, 'invalid-payload'],
  ['judging is not a terminal verdict', judge, (x) => { x.event.data.verdict = 'judging'; }, 'invalid-payload'],
  ['pending is not a terminal verdict', judge, (x) => { x.event.data.verdict = 'pending'; }, 'invalid-payload'],
  ['legacy casing in domain verdict', judge, (x) => { x.event.data.verdict = 'ACCEPTED'; }, 'invalid-payload'],
  ['grant without expiry', 'entitlement-granted', (x) => { delete x.event.data.premium_until; }, 'invalid-payload'],
  ['extension without expiry', 'entitlement-extended', (x) => { delete x.event.data.premium_until; }, 'invalid-payload'],
  ['revocation with an expiry', 'entitlement-revoked', (x) => { x.event.data.premium_until = x.event.time; }, 'invalid-payload'],
];
for (const [label, name, change, expected] of shapeNegatives) {
  test(label + ' => ' + expected, () => {
    const record = fixture(name);
    change(record);
    assert.equal(checkConsumer(record), expected);
    assert.equal(checkProducer(record), expected);
  });
}

const correlationCases = JSON.parse(readFileSync(new URL('correlation-fixtures.json', import.meta.url), 'utf8'));
for (const item of correlationCases) {
  test('correlation ' + item.name, () => {
    const record = fixture(item.fixture);
    if (Object.hasOwn(item, 'context')) record.context = item.context;
    if (Object.hasOwn(item, 'correlationid')) record.event.correlationid = item.correlationid;
    else delete record.event.correlationid;
    assert.equal(checkConsumer(record), item.consumer);
    assert.equal(checkProducer(record), item.producer);
  });
}

for (const [idSource, getUnprovenId] of [
  ['event ID', (event) => event.id],
  ['AttemptID', (event) => event.data.attempt_id],
]) {
  test('unknown request origin cannot infer correlation from ' + idSource, () => {
    const record = fixture(judge);
    record.context = { origin: 'unknown' };
    record.event.correlationid = getUnprovenId(record.event);
    assert.equal(checkConsumer(record), 'accepted');
    assert.equal(checkProducer(record), 'invalid-correlation');
    record.context.originatingRequestId = record.event.correlationid;
    assert.equal(checkProducer(record), 'invalid-correlation');
  });
}

const producerNegatives = [
  ['source does not identify the registered producer', 'quiz-answered',
    (x) => { x.event.source = 'astracode/quiz-service'; }, 'routing-mismatch'],
  ['topic follows event domain instead of producer', 'quiz-answered',
    (x) => { x.topic = 'astracode.quiz.events'; }, 'routing-mismatch'],
  ['key differs from subject', judge, (x) => { x.key = '82'; }, 'routing-mismatch'],
  ['subject and key agree but identify the wrong aggregate', judge,
    (x) => { x.key = x.event.subject = '82'; }, 'routing-mismatch'],
  ['recipient ID used as reminder subject and key', reminder,
    (x) => { x.key = x.event.subject = x.event.data.user_id; }, 'routing-mismatch'],
  ['request loses originating correlation', judge,
    (x) => { delete x.event.correlationid; }, 'invalid-correlation'],
  ['request correlation differs from context', judge,
    (x) => { x.context.originatingRequestId = 'fa9b767f-be10-48e4-9640-0000000000dd'; }, 'invalid-correlation'],
  ['missing origin context', judge, (x) => { delete x.context; }, 'invalid-correlation'],
  ['scheduled event carries request correlation', reminder,
    (x) => { x.event.correlationid = 'fa9b767f-be10-48e4-9640-0000000000cc'; }, 'invalid-correlation'],
  ['scheduled context claims a request ID', reminder,
    (x) => { x.context.originatingRequestId = 'fa9b767f-be10-48e4-9640-0000000000cc'; }, 'invalid-correlation'],
  ['scheduled-only event claims request origin', reminder,
    (x) => { x.context = { origin: 'request', originatingRequestId: 'fa9b767f-be10-48e4-9640-0000000000cc' }; x.event.correlationid = 'fa9b767f-be10-48e4-9640-0000000000cc'; }, 'invalid-correlation'],
  ['scheduled-only event has unverified origin', reminder,
    (x) => { x.context = { origin: 'unknown' }; }, 'invalid-correlation'],
  ['free-text pre-check failure detail', 'pre-check-problem-failed',
    (x) => { x.event.data.reason = 'synthetic'; }, 'undeclared-payload-field'],
  ['author email in pre-check event', 'pre-check-quiz-failed',
    (x) => { x.event.data.email = 'author@example.invalid'; }, 'undeclared-payload-field'],
  ['token in envelope', 'auth-verified', (x) => { x.event.token = 'synthetic'; }, 'undeclared-envelope-field'],
  ['token in payload', 'auth-verified', (x) => { x.event.data.token = 'synthetic'; }, 'undeclared-payload-field'],
  ['email in reminder payload', reminder, (x) => { x.event.data.email = 'recipient@example.invalid'; }, 'undeclared-payload-field'],
  ['free-text moderation comment', denied, (x) => { x.event.data.comment = 'synthetic'; }, 'undeclared-payload-field'],
  ['submission source code', judge, (x) => { x.event.data.source_code = 'synthetic'; }, 'undeclared-payload-field'],
  ['submission testcase output', judge, (x) => { x.event.data.test_cases = []; }, 'undeclared-payload-field'],
];
for (const [label, name, change, expected] of producerNegatives) {
  test(label + ' => ' + expected, () => {
    const record = fixture(name);
    change(record);
    assert.equal(checkProducer(record), expected);
  });
}
test('consumer accepts future optional envelope and payload fields', () => {
  const payloadExtension = fixture(denied);
  payloadExtension.event.data.future_optional = { synthetic: true };
  assert.equal(checkConsumer(payloadExtension), 'accepted');
  assert.equal(checkProducer(payloadExtension), 'undeclared-payload-field');
  const envelopeExtension = fixture(denied);
  envelopeExtension.event.futureextension = true;
  assert.equal(checkConsumer(envelopeExtension), 'accepted');
  assert.equal(checkProducer(envelopeExtension), 'undeclared-envelope-field');
});

test('two reminder recipients share contest subject and key, with distinct event IDs', () => {
  const first = fixture(reminder);
  const second = fixture('reminder-second');
  assert.equal(first.event.subject, second.event.subject);
  assert.equal(first.key, second.key);
  assert.notEqual(first.event.id, second.event.id);
  assert.notEqual(first.event.data.user_id, second.event.data.user_id);
  for (const record of [first, second]) {
    assert.equal(record.context.origin, 'scheduled');
    assert.ok(!Object.hasOwn(record.event, 'correlationid'));
  }
  const request = fixture(judge);
  assert.equal(request.context.origin, 'request');
  assert.equal(request.event.correlationid, request.context.originatingRequestId);
});

const identityFixtures = JSON.parse(readFileSync(new URL('identity-fixtures.json', import.meta.url), 'utf8'));
const facts = Object.fromEntries(Object.entries(identityFixtures.facts).map(([name, { v1Fixture, v2 }]) => [
  name, { v1: fixture(v1Fixture), v2 },
]));

test('synthetic version pairs preserve fact identity and have distinct publication types', () => {
  const ids = new Set();
  for (const { v1, v2 } of Object.values(facts)) {
    for (const field of ['id', 'source', 'subject', 'time', 'correlationid']) {
      assert.equal(v2.event[field], v1.event[field], field);
    }
    assert.equal(v2.key, v1.key);
    assert.equal(v2.topic, v1.topic);
    assert.equal(v2.event.data.decision, v1.event.data.decision);
    assert.equal(v2.event.type, v1.event.type.replace(/\.v1$/, '.v2'));
    assert.equal(checkProducer(v1), 'accepted');
    assert.equal(checkConsumer(v2), 'skip-unsupported-type');
    assert.equal(checkProducer(v2), 'unsupported-producer-type');
    assert.ok(!ids.has(v1.event.id), 'backlog must be a distinct fact');
    ids.add(v1.event.id);
  }
});

// In-memory model for one consumer effect in a fixture. These steps exercise contract semantics.
function applyFixtureDelivery(selectedType, { event }, processed) {
  if (event.type !== selectedType) return 'skip-unsupported-type';
  if (processed.has(event.id)) return 'already-processed';
  processed.add(event.id);
  return 'applied';
}

for (const { name, steps } of identityFixtures.scenarios) {
  test(name, () => {
    const processed = new Set();
    for (const step of steps) {
      const versions = facts[step.fact];
      const selectedType = versions[step.selectedVersion].event.type;
      const delivery = versions[step.deliveredVersion];
      assert.equal(applyFixtureDelivery(selectedType, delivery, processed), step.result);
      assert.deepEqual(processed, new Set(step.processed.map((fact) => facts[fact].v1.event.id)));
    }
  });
}

function sizedWireValue(bytes, unit) {
  const record = fixture(judge);
  record.event.data.future_optional = '';
  const padding = bytes - wireValueBytes(record.event);
  const width = Buffer.byteLength(unit, 'utf8');
  record.event.data.future_optional = unit.repeat(Math.floor(padding / width)) + 'x'.repeat(padding % width);
  return record;
}

for (const [label, unit] of [['ASCII', 'a'], ['Unicode', '\u00e9']]) {
  test(label + ' wire value: consumer boundary and producer allowlist', () => {
    assert.equal(registry.maxValueBytes, 65536);
    const maximum = sizedWireValue(65536, unit);
    const oversize = sizedWireValue(65537, unit);
    assert.equal(wireValueBytes(maximum.event), 65536);
    assert.equal(wireValueBytes(oversize.event), 65537);
    assert.ok(Buffer.byteLength(JSON.stringify(maximum), 'utf8') > 65536, 'wrapper is not the wire value');
    if (label === 'Unicode') assert.ok(JSON.stringify(oversize.event).length < 65536);
    assert.equal(checkConsumer(maximum), 'accepted');
    assert.equal(checkConsumer(oversize), 'value-too-large');
    assert.equal(checkProducer(maximum), 'undeclared-payload-field');
    assert.equal(checkProducer(oversize), 'value-too-large');
  });
}
