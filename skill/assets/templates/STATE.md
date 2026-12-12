# STATE — {{PROJECT_NAME}}

<!-- 기계적 재개 상태 — 세션·단계 경계마다 덮어쓴다.
     새 세션은 이 파일을 먼저 읽고 next_action부터 이어간다. 이력은 WORKLOG.md 담당. -->

status: in_progress        # in_progress | blocked | done
current_phase: {{CURRENT_PHASE}}   # MASTER_PLAN.md의 Phase 번호 기준

updated: {{DATETIME_WITH_TIMEZONE}}
completed: []
pending: [{{PENDING_PHASES}}]
last_checkpoint: 하네스 스캐폴딩 완료
next_action: {{NEXT_ACTION}}
blockers:
