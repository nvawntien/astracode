import { readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';

const load = (name) => JSON.parse(readFileSync(new URL('../' + name, import.meta.url), 'utf8'));
export const registry = load('registry.json');
export const examples = load('examples.json');

const ajv = new Ajv2020({ strict: true, strictRequired: false, validateFormats: true });
addFormats(ajv, { mode: 'full', formats: ['uuid', 'date-time'] });

const envelopeSchema = load('envelope.schema.json');
const validateEnvelope = ajv.compile(envelopeSchema);
const eventSchemas = new Map(Object.entries(registry.events).map(([type, route]) => {
  const schema = load(route.schema);
  return [type, { validate: ajv.compile(schema), fields: new Set(Object.keys(schema.properties)) }];
}));
const envelopeFields = new Set(Object.keys(envelopeSchema.properties));

export function wireValueBytes(event) {
  return Buffer.byteLength(JSON.stringify(event), 'utf8');
}

// Raw Kafka input is authoritative. JSON.parse context.source prevents int64 rounding.
export function decodeRaw(rawValue) {
  const bytes = Buffer.isBuffer(rawValue) ? rawValue : Buffer.from(rawValue, 'utf8');
  if (bytes.length > registry.maxValueBytes) throw new Error('value-too-large');
  const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  return JSON.parse(text, (key, value, context) => {
    if (typeof value === 'number' && Number.isInteger(value) && !Number.isSafeInteger(value)) {
      if (!/^-?[0-9]+$/.test(context.source)) return value;
      return BigInt(context.source);
    }
    return value;
  });
}

function schemaValue(value, path = '') {
  const identity = /^data\.(submission_id|problem_id|content_id)$/.test(path);
  if (typeof value === 'bigint') {
    if (identity && (value < 1n || value > 9223372036854775807n)) throw new Error('invalid-numeric-identity');
    // Range is checked exactly above; Ajv sees a representative integer only.
    return Number.MAX_SAFE_INTEGER;
  }
  if (identity && typeof value === 'number' && !Number.isSafeInteger(value) && Number.isInteger(value)) {
    throw new Error('invalid-numeric-identity');
  }
  if (Array.isArray(value)) return value.map((item, index) => schemaValue(item, path + '.' + index));
  if (value && typeof value === 'object') return Object.fromEntries(
    Object.entries(value).map(([key, item]) => [key, schemaValue(item, path ? path + '.' + key : key)]));
  return value;
}

export function checkConsumer(record) {
  let event;
  try {
    event = record.rawValue === undefined ? record.event : decodeRaw(record.rawValue);
    if (record.rawValue === undefined && wireValueBytes(event) > registry.maxValueBytes) return 'value-too-large';
  } catch (error) {
    return ['value-too-large', 'invalid-numeric-identity'].includes(error.message) ? error.message : 'invalid-envelope';
  }
  if (!event || typeof event !== 'object' || Array.isArray(event)) return 'invalid-envelope';
  let projected;
  try { projected = schemaValue(event); } catch { return 'invalid-numeric-identity'; }
  if (!validateEnvelope(projected)) return 'invalid-envelope';
  const schema = eventSchemas.get(event.type);
  if (!schema) return 'skip-unsupported-type';
  if (!schema.validate(projected.data)) return 'invalid-payload';
  const route = registry.events[event.type];
  const producer = registry.producers[route.producer];
  if (event.source !== producer.source || record.topic !== producer.topic ||
      event.subject !== String(event.data[route.subjectField]) || record.key !== event.subject) return 'routing-mismatch';
  for (const [key, value] of Object.entries(event.data)) {
    if (key.endsWith('_revision') && (BigInt(value) > 9223372036854775807n)) return 'invalid-payload';
  }
  if (event.type === 'astracode.contest.starting-soon.v1') {
    const d = event.data;
    if (Date.parse(d.starts_at) - Date.parse(d.remind_at) !== 1800000 || d.expires_at !== d.starts_at ||
        Date.parse(event.time) < Date.parse(d.remind_at) || Date.parse(event.time) >= Date.parse(d.expires_at)) return 'invalid-payload';
  }
  return 'accepted';
}

export function checkProducer(record) {
  const result = checkConsumer(record);
  if (result === 'skip-unsupported-type') return 'unsupported-producer-type';
  if (result !== 'accepted') return result;

  const { topic, key, context } = record;
  const event = record.rawValue === undefined ? record.event : decodeRaw(record.rawValue);
  const route = registry.events[event.type];
  const producer = registry.producers[route.producer];
  const aggregate = event.data[route.subjectField];
  if (event.source !== producer.source || topic !== producer.topic ||
      event.subject !== String(aggregate) || key !== event[registry.kafkaKey]) {
    return 'routing-mismatch';
  }
  if (Object.keys(event).some((field) => !envelopeFields.has(field))) return 'undeclared-envelope-field';
  const { fields } = eventSchemas.get(event.type);
  if (Object.keys(event.data).some((field) => !fields.has(field))) return 'undeclared-payload-field';

  const origin = context?.origin;
  if (!['request', 'scheduled', 'unknown'].includes(origin) ||
      (route.correlation === 'scheduled-only' && origin !== 'scheduled')) {
    return 'invalid-correlation';
  }
  if (!Object.hasOwn(context, 'originatingRequestId')) {
    return Object.hasOwn(event, 'correlationid') ? 'invalid-correlation' : 'accepted';
  }
  // Envelope validation has already checked the UUID format of a present correlationid.
  return origin === 'request' && Object.hasOwn(event, 'correlationid') &&
    event.correlationid === context.originatingRequestId ? 'accepted' : 'invalid-correlation';
}
