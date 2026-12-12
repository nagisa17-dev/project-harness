# AUTH FLOW — {{PROJECT_NAME}}

> 로그인·세션 관리의 단일 기준 문서. 최종 갱신 — {{DATE}}
> 비밀번호·토큰 값은 절대 기록하지 않는다. 환경 변수 이름만.

## 로그인 단계

1. {{LOGIN_STEP_1}}
2. {{LOGIN_STEP_2}}

## 세션 관리

- 세션 저장 방식 — {{SESSION_STORAGE}} (예: Playwright 영속 컨텍스트 경로)
- 만료 감지 — {{EXPIRY_SIGNAL}}
- 재로그인 절차 — {{RELOGIN}}

## 2FA / 캡차 / 계정 잠금

| 신호 | 감지 방법 | 정책 |
|---|---|---|
| 2FA 요구 | {{TFA_SIGNAL}} | 즉시 중단 + 알림, 수동 개입 대기 |
| 캡차 | {{CAPTCHA_SIGNAL}} | 즉시 중단 + 알림 |
| 계정 잠금 의심 | {{LOCK_SIGNAL}} | 실행 중지, 수동 확인 전 재시도 금지 |
