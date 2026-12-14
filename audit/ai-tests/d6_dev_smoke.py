"""D6 dev 배포 API 시험 (AI 테스트, 2026-12-14 한부용 세션의 Claude Code 작성).

실행: python audit/ai-tests/d6_dev_smoke.py  (필요: requests, Pillow)
- 게스트 토큰 2개를 새로 발급해 쓰고(일일 발급 한도를 2 소모), 만든 세션은 마지막에 취소한다.
- 사진 1장은 실제 Vision 판정을 부른다(외부 AI 호출 1회).
- 토큰·키는 저장하거나 출력하지 않는다.
"""
import io
import json
import os
import sys
import time
import uuid

import requests
from PIL import Image

B = os.environ.get("ONECOOK_BASE", "https://d15uha3pqt17lt.cloudfront.net")
RECIPE = os.environ.get("ONECOOK_RECIPE", "MF-8-v3")  # 카탈로그 카레라이스
CONSENT = {"version": "v1", "items": {"privacy": True, "history_storage": True, "test_photo_storage": False}}
R = []


def rec(tc, step, ok, detail):
    R.append({"tc": tc, "step": step, "result": "PASS" if ok else "FAIL", "detail": detail})
    print(tc, step, R[-1]["result"], detail)


def code(r):
    try:
        return r.json().get("error", {}).get("code")
    except ValueError:
        return None


def post(url, body, h, key=None):
    return requests.post(B + url, json=body, headers={**h, "Idempotency-Key": key or str(uuid.uuid4())}, timeout=30)


def wait(job, h, limit=60):
    t0 = time.time()
    while time.time() - t0 < limit:
        j = requests.get(B + f"/v1/jobs/{job}", headers=h, timeout=30).json()
        if j.get("status") in ("completed", "failed", "waiting_input"):
            return j, time.time() - t0
        time.sleep(1)
    return j, time.time() - t0


def guest():
    r = requests.post(B + "/v1/guest-tokens", headers={"Idempotency-Key": str(uuid.uuid4())}, timeout=30)
    if r.status_code != 201:
        sys.exit(f"guest token {r.status_code} {code(r)}")
    j = r.json()
    return {"Authorization": "Bearer " + (j.get("token") or j.get("access_token"))}


r = requests.get(B + "/v1/me", timeout=30)
rec("TC-18", "1 무인증 /v1/me", r.status_code == 401 and code(r) == "AUTH_REQUIRED", f"{r.status_code} {code(r)}")
r = requests.get(B + "/v1/sessions?state=saved", timeout=30)
rec("TC-18", "1 무인증 이력", r.status_code == 401, f"{r.status_code} {code(r)}")

H1, H2 = guest(), guest()
r = requests.get(B + "/v1/recipes", params={"q": "카레"}, headers=H1, timeout=30)
rec("TC-02", "1 recipes q=카레", r.ok and len(r.json().get("items", [])) > 0, f"{r.status_code} items={len(r.json().get('items', []))}")
r = requests.get(B + "/v1/recipes", params={"q": "zzqx없는메뉴"}, headers=H1, timeout=30)
rec("TC-02", "2 없는 메뉴", r.ok and not r.json().get("items") and "suggestions" in r.json(), f"{r.status_code} keys={list(r.json())}")
r = requests.get(B + "/v1/appliance-models", headers=H1, timeout=30)
rec("TC-01", "가전 모델 목록", r.ok and len(r.json().get("items", [])) > 0, f"{r.status_code} models={len(r.json().get('items', []))}")
r = requests.get(B + "/v1/user-appliances", headers=H1, timeout=30)
rec("TC-01", "내 가전 목록", r.status_code == 200, f"{r.status_code} {code(r)}")

for h in (H1, H2):
    post("/v1/me/consents", CONSENT, h)
body = {"guide_mode": "reference", "recipe_ids": [RECIPE], "servings": 1, "appliance_ids": []}
r = post("/v1/sessions", {**body, "typo": True}, H1)
rec("TC-04", "1-2 미등록 필드", r.status_code == 422, f"{r.status_code} {code(r)}")
r = post("/v1/sessions", {**body, "servings": 0}, H1)
rec("TC-04", "1 servings 0", r.status_code == 422, f"{r.status_code} {code(r)}")
k = str(uuid.uuid4())
a, b = post("/v1/sessions", body, H1, k), post("/v1/sessions", body, H1, k)
same = a.ok and b.ok and a.json().get("session_id") == b.json().get("session_id")
rec("TC-14", "1 같은 키+같은 본문", a.status_code == 202 and b.status_code == 202 and same, f"{a.status_code}/{b.status_code} same_session={same}")
c = post("/v1/sessions", {**body, "servings": 2}, H1, k)
rec("TC-14", "2 같은 키+다른 본문", c.status_code == 409 and code(c) == "KEY_CONFLICT", f"{c.status_code} {code(c)}")
sid, job = a.json()["session_id"], a.json()["job_id"]
d = post("/v1/sessions", body, H1)
rec("TC-04", "2 진행 중 세션 있음", d.status_code == 409 and code(d) == "ACTIVE_SESSION_EXISTS", f"{d.status_code} {code(d)}")
j, sec = wait(job, H1)
rec("TC-03", "계획 작업 완료(reference)", j.get("status") == "completed", f"{j.get('status')} {sec:.1f}s")
r = requests.get(B + f"/v1/sessions/{sid}", headers=H2, timeout=30)
rec("TC-18", "2 다른 사용자 세션", r.status_code == 404, f"{r.status_code} {code(r)}")
r = requests.get(B + f"/v1/jobs/{job}", headers=H2, timeout=30)
rec("TC-18", "2 다른 사용자 job", r.status_code == 404, f"{r.status_code} {code(r)}")
s = requests.get(B + f"/v1/sessions/{sid}", headers=H1, timeout=30).json()
st = post(f"/v1/sessions/{sid}/start", {"plan_version": s["plan_version"]}, H1)
s = st.json()
rec("TC-03", "4 시작 → cooking", st.status_code == 200 and s.get("state") == "cooking", f"{st.status_code} {s.get('state')}")


def send(data, name="p.jpg", ctype="image/jpeg"):
    form = {"task_id": s["tasks"][0]["task_id"], "plan_version": s["plan_version"]}
    return requests.post(B + f"/v1/sessions/{sid}/photos", data=form, files={"photo": (name, data, ctype)},
                         headers={**H1, "Idempotency-Key": str(uuid.uuid4())}, timeout=60)


r = send(b"x" * (5 * 1024 * 1024 + 1))
rec("TC-10", "1 5MB 초과", r.status_code == 413, f"{r.status_code} {code(r)}")
r = send(b"not an image", "a.txt", "text/plain")
rec("TC-10", "2 이미지 아님", r.status_code == 415, f"{r.status_code} {code(r)}")
f = io.BytesIO()
Image.new("RGB", (640, 480), (3, 3, 3)).save(f, "JPEG")
r = send(f.getvalue())
j, sec = wait(r.json()["job_id"], H1) if r.status_code == 202 else ({}, 0)
res = j.get("result") or {}
rec("TC-12", "어두운 사진 → 재촬영", res.get("next_action") == "RETAKE",
    f"{r.status_code} {j.get('status')} judgement={res.get('judgement')} reason={res.get('unknown_reason')} next={res.get('next_action')} {sec:.1f}s")
s2 = requests.get(B + f"/v1/sessions/{sid}", headers=H1, timeout=30).json()
rec("TC-12", "plan_version 불변", s2.get("plan_version") == s.get("plan_version"), f"{s.get('plan_version')}->{s2.get('plan_version')}")
r = post(f"/v1/sessions/{sid}/finish", {"plan_version": s2["plan_version"]}, H1)
rec("TC-17", "1 미완료 finish", r.status_code == 409, f"{r.status_code} {code(r)}")
r = post(f"/v1/sessions/{sid}/cancel", {"plan_version": s2["plan_version"], "reason": "user_stop"}, H1)
print("cleanup cancel", r.status_code)
print(json.dumps({"pass": sum(x["result"] == "PASS" for x in R), "total": len(R)}))
