import os
import json
from engine.graph.state import ChachaState
from engine.tools.file_io import WorkspaceManager
from dotenv import load_dotenv

# 워크스페이스 매니저 초기화 (최상위 chacha 디렉토리 기준)
manager = WorkspaceManager("./workspace")

# 1. 여기서 .env 파일의 내용을 시스템 환경변수로 싹 다 불러옵니다.
load_dotenv()

# 2. 이제 코드 어디서든 os.getenv() 로 꺼내 쓸 수 있습니다.
# (실제로는 LangChain 같은 라이브러리가 알아서 환경변수를 찾아 쓰기도 합니다)
my_api_key = os.getenv("OPENAI_API_KEY")

def lead_node(state: ChachaState) -> ChachaState:
    """
    [👑 리드 에이전트: 계획 및 할당] 
    """
    print("\n[Lead Agent] 👑 사용자 요청을 분석하고 작업을 분할합니다...")
    user_request = state.get("user_request", "요청 없음")

    # 시뮬레이션: 워크오더 발행
    simulated_response = f"""
    [ACTION_OUTPUT]
    {{
      "thought_process": "m-back에게 API 규격 설계를 할당합니다.",
      "action": "CREATE_WORK_ORDER",
      "files_to_create": [
        {{
          "filepath": "lead/work-orders/WO-20260428-002.md",
          "assignee": "m-back",
          "content": "# 작업 목표\\n{user_request} 기반 API 설계\\n\\n# 요구사항\\n- 비동기 처리(async) 필수"
        }}
      ]
    }}
    [/ACTION_OUTPUT]
    """

    parsed = manager.parse_llm_response(simulated_response)
    if parsed and parsed.get("action") == "CREATE_WORK_ORDER":
        for file_info in parsed.get("files_to_create", []):
            manager.write_file(file_info["filepath"], file_info["content"])
            state["current_wo_path"] = file_info["filepath"]
            state["assigned_agent"] = file_info["assignee"]
        
        state["next_step"] = "worker"
    else:
        state["error_message"] = "Lead Agent 파싱 실패"
        state["next_step"] = "end"

    return state


def worker_node(state: ChachaState) -> ChachaState:
    """
    [🧑‍💻 워커 에이전트: 실행 및 구현]
    """
    wo_path = state.get("current_wo_path")
    agent_name = state.get("assigned_agent")
    
    print(f"\n[Worker Agent: {agent_name}] 🧑‍💻 지시서 수령. 실무 코딩을 시작합니다...")

    # 시뮬레이션: 코드 생성 결과물
    task_filename = f"agents/{agent_name}/tasks/main.py"
    task_content = """# 테스트용 백엔드 코드
@app.get('/api/v1/comics')
async def get_comics():
    pass
"""
    
    if manager.write_file(task_filename, task_content):
        state["current_task_path"] = task_filename
        # ★ 워커 작업이 끝나면 무조건 검수자(reviewer)에게 넘깁니다.
        state["next_step"] = "reviewer" 
    else:
        state["next_step"] = "end"

    return state


def reviewer_node(state: ChachaState) -> ChachaState:
    """
    [👑 리드 에이전트: 결과물 검수 (Review)]
    워커가 작성한 결과물이 원래 발행된 워크오더의 요구사항을 충족하는지 확인합니다.
    """
    print("\n[Lead Agent] 🧐 워커의 결과물을 검수합니다...")
    
    wo_path = state.get("current_wo_path")
    task_path = state.get("current_task_path")
    agent_name = state.get("assigned_agent")

    # 1. 원본 지시서(WO)와 워커의 산출물(TASK)을 모두 읽어옵니다.
    wo_content = manager.read_file(wo_path)
    task_content = manager.read_file(task_path)

    # 2. LLM 검수 시뮬레이션
    # 실제 환경: LLM에게 "wo_content를 기준으로 task_content를 평가해. 통과면 PASS, 아니면 REJECT를 줘" 라고 프롬프트를 보냄.
    
    # 지금은 코드를 분석해보니 'async' 키워드가 잘 들어가 있다고 가정한 시뮬레이션입니다.
    is_passed = True  # (테스트를 위해 True로 설정. 만약 REJECT를 테스트하고 싶다면 False로 변경)

    if is_passed:
        print(f"[Lead Agent] ✅ 검수 통과! {agent_name}의 작업이 완벽합니다. 프로세스를 종료합니다.")
        # 통과했으므로 다음 단계를 'end'로 설정하여 순환 고리를 끊습니다.
        state["next_step"] = "end"
        
        # 합격 기록을 파일로 남깁니다.
        review_path = f"lead/decisions/REV-PASS-{agent_name}.md"
        manager.write_file(review_path, f"# 검수 통과 보고서\n- 대상: {task_path}\n- 평가: 요구사항(비동기 로직) 완벽히 충족됨.")
        
    else:
        print(f"[Lead Agent] ❌ 검수 반려! {agent_name}의 작업에 수정이 필요합니다. 재작업을 지시합니다.")
        # 반려 사유를 담은 피드백 파일(새로운 WO)을 생성합니다.
        feedback_path = f"lead/work-orders/WO-REJECT-{agent_name}.md"
        manager.write_file(feedback_path, f"# 재작업 지시서\n- 대상: {task_path}\n- 반려 사유: 비동기(async) 키워드가 누락되었습니다. 수정하세요.")
        
        # 상태를 업데이트하여 다음 턴에 다시 워커가 일하도록 되돌려 보냅니다. (무한 루프 방지 장치는 추후 필요)
        state["current_wo_path"] = feedback_path
        state["next_step"] = "worker"

    return state