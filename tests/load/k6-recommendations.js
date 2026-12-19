import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  vus: 20,
  duration: "1m",
  thresholds: {
    http_req_duration: ["p(95)<300"],
    http_req_failed: ["rate<0.01"],
  },
};

const payload = JSON.stringify({
  request_id: "load-test",
  profile: { age: 54, sex: "M", bmi: 31.2, icd10: ["I10", "M42"],
             goals: ["rehabilitation"], budget_rub: 90000, duration_days: 14 },
  context: { channel: "web", booking: true, lead_time_days: 45 },
  options: { top_n: 5 },
});

export default function () {
  const base = __ENV.BASE_URL || "http://localhost:8080";
  const res = http.post(`${base}/v1/recommendations`, payload, {
    headers: { "Content-Type": "application/json" },
  });
  check(res, { "status 200": (r) => r.status === 200 });
  sleep(0.2);
}
