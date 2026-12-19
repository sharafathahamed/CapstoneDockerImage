// Runs the 10 / 50 / 100 req/s profiles back to back (3 min each) against one target.
// k6 run -e BASE_URL=http://HOST -e TARGET=aws-region-a --out csv=results/aws-region-a-run1.csv scripts/bench.js
// Repeat 3 times per target from the SAME client machine. Then: python3 scripts/summarise.py results/*.csv
import http from 'k6/http';
import { check } from 'k6';
const stage = (rate, start) => ({ executor: 'constant-arrival-rate', rate, timeUnit: '1s', duration: '3m',
  startTime: start, preAllocatedVUs: rate * 2, maxVUs: rate * 6, tags: { load: `${rate}rps` } });
export const options = {
  scenarios: { r10: stage(10, '0s'), r50: stage(50, '3m30s'), r100: stage(100, '7m') },
  thresholds: { 'http_req_duration{load:10rps}': ['p(95)<2000'], 'http_req_duration{load:50rps}': ['p(95)<2000'],
    'http_req_duration{load:100rps}': ['p(95)<3000'] },
  tags: { target: __ENV.TARGET || 'unnamed' },
};
export default function () {
  const r = http.get(`${__ENV.BASE_URL}/bench?work=standard`);
  check(r, { 'status 200': (x) => x.status === 200 });
}
