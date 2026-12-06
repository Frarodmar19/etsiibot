import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    carga: {
      executor: 'constant-arrival-rate',
      rate: Number(__ENV.RITMO || 20),
      timeUnit: '1s',
      duration: __ENV.DURACION || '2m',
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<2000'],
  },
};

const URL = __ENV.URL_CARGA || 'http://localhost:5679/webhook/carga';

export default function () {
  const r = http.post(URL, JSON.stringify({ origen: 'k6' }), {
    headers: { 'Content-Type': 'application/json' },
  });
  check(r, { 'respuesta 200': (res) => res.status === 200 });
}
