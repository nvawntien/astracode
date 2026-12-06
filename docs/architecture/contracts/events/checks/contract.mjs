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

export function checkConsumer({ event }) {
  if (!event || typeof event !== 'object' || Array.isArray(event)) return 'invalid-envelope';
  if (wireValueBytes(event) > registry.maxValueBytes) return 'value-too-large';
  if (!validateEnvelope(event)) return 'invalid-envelope';
  const schema = eventSchemas.get(event.type);
  if (!schema) return 'skip-unsupported-type';
  return schema.validate(event.data) ? 'accepted' : 'invalid-payload';
}

export function checkProducer(record) {
  const result = checkConsumer(record);
  if (result === 'skip-unsupported-type') return 'unsupported-producer-type';
  if (result !== 'accepted') return result;

  const { event, topic, key, context } = record;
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
