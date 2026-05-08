from typing import TypedDict, Optional

class ChachaState(TypedDict):
    """
    Chacha OS의 상태 머신이 기억할 데이터 구조입니다.
    이 상태(State) 데이터가 노드(에이전트) 사이를 계속 이동하며 업데이트됩니다.
    """
    # 1. 초기 요청
    user_request: str                # 사용자의 최초 지시사항
    
    # 2. 리드 에이전트의 결정
    current_wo_path: Optional[str]   # 생성된 Work Order(지시서) 파일 경로
    assigned_agent: Optional[str]    # 할당된 워커 에이전트 이름 (예: m-back, m-front)
    
    # 3. 워커 에이전트의 결과
    current_task_path: Optional[str] # 워커가 작성한 결과물 파일 경로
    
    # 4. 시스템 흐름 제어
    next_step: str                   # 다음에 실행할 노드 (예: 'worker', 'reviewer', 'end')
    error_message: Optional[str]     # 오류 발생 시 기록