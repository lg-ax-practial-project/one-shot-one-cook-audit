"""D6 dev 배포 API 시험 (AI 테스트, 2026-12-14 한부용 세션의 Claude Code 작성).

실행: python audit/ai-tests/d6_dev_smoke.py  (필요: requests, Pillow)
- 게스트 토큰 2개를 새로 발급해 쓰고, 만든 세션은 마지막에 취소한다.
  게스트 한도는 서버 전체 24시간 20개다(모든 사용자 공용). 하루 몇 번만, 시연 당일에는 돌리지 않는다.
- 판정은 D6 기대 결과를 항목별로 엄격하게 본다(TC-12는 이유 값·안내·버전·시간을 따로 판정).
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

sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔(cp949)에서 출력 문자 때문에 중간에 멈추지 않게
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
rec("TC-03", "3 계획 완료(한 메뉴 reference, TC-03 일부, 두 메뉴·취향은 미시험)", j.get("status") == "completed", f"{j.get('status')} {sec:.1f}s")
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
t_upload = time.time()  # M-16은 업로드 요청 시작부터 잰다(업로드 시간 포함)
r = send(f.getvalue())
j, _ = wait(r.json()["job_id"], H1) if r.status_code == 202 else ({}, 0)
sec = time.time() - t_upload if j.get("status") == "completed" else float("inf")  # 업로드·판정 실패는 시간 검사도 실패
res = j.get("result") or {}
# D6 TC-12 기대 결과를 항목별로 따로 판정한다(하나라도 어긋나면 TC-12 FAIL)
rec("TC-12", "UNKNOWN + RETAKE", res.get("judgement") == "UNKNOWN" and res.get("next_action") == "RETAKE",
    f"{r.status_code} {j.get('status')} judgement={res.get('judgement')} next={res.get('next_action')}")
rec("TC-12", "unknown_reason in DARK·BLUR·STEAM", res.get("unknown_reason") in ("DARK", "BLUR", "STEAM"),
    f"reason={res.get('unknown_reason')}")
rec("TC-12", "이유·촬영 방법 안내 문구", bool(res.get("message")), f"message_len={len(res.get('message') or '')}")
s2 = requests.get(B + f"/v1/sessions/{sid}", headers=H1, timeout=30).json()
rec("TC-12", "plan_version 불변", s2.get("plan_version") == s.get("plan_version"), f"{s.get('plan_version')}->{s2.get('plan_version')}")
rec("M-16", "재촬영 판정 3초 이내(업로드 시작~job 완료 관측, 1초 폴링)", sec <= 3, f"{sec:.1f}s")
r = post(f"/v1/sessions/{sid}/finish", {"plan_version": s2["plan_version"]}, H1)
rec("TC-17", "1 미완료 finish", r.status_code == 409, f"{r.status_code} {code(r)}")
r = post(f"/v1/sessions/{sid}/cancel", {"plan_version": s2["plan_version"], "reason": "user_stop"}, H1)
print("cleanup cancel", r.status_code)
print(json.dumps({"pass": sum(x["result"] == "PASS" for x in R), "total": len(R)}))
