import os
from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END

# 내부 모듈 임포트
from engine.graph.state import ChachaState
from engine.nodes import lead_node, worker_node, reviewer_node

class ChachaEngine:
    def __init__(self):
        self.workflow = StateGraph(ChachaState)
        self._build_graph()
        self.app = self.workflow.compile()

    def _router(self, state: ChachaState) -> Literal["worker_node", "reviewer_node", "end"]:
        """
        [교통정리] next_step 값에 따라 다음 에이전트를 결정합니다.
        """
        step = state.get("next_step", "end")
        if step == "worker":
            return "worker_node"
        elif step == "reviewer":
            return "reviewer_node"
        return "end"

    def _build_graph(self):
        """
        [노드 연결] 에이전트 간의 연결 고리를 정의합니다.
        """
        # 1. 노드 등록
        self.workflow.add_node("lead_node", lead_node)
        self.workflow.add_node("worker_node", worker_node)
        self.workflow.add_node("reviewer_node", reviewer_node)

        # 2. 흐름 정의
        self.workflow.set_entry_point("lead_node")

        # Lead -> (Worker 또는 종료)
        self.workflow.add_conditional_edges(
            "lead_node", 
            self._router,
            {"worker_node": "worker_node", "end": END}
        )

        # Worker -> (Reviewer 또는 종료)
        self.workflow.add_conditional_edges(
            "worker_node", 
            self._router,
            {"reviewer_node": "reviewer_node", "end": END}
        )

        # Reviewer -> (Worker 재작업 또는 종료)
        self.workflow.add_conditional_edges(
            "reviewer_node", 
            self._router,
            {"worker_node": "worker_node", "end": END}
        )

    def run(self, user_request: str):
        """
        [시스템 가동] 사용자의 요청을 입력받아 전체 사이클을 실행합니다.
        """
        initial_state = {
            "user_request": user_request,
            "current_wo_path": None,
            "assigned_agent": None,
            "current_task_path": None,
            "next_step": "",
            "error_message": None
        }
        
        print(f"🚀 [Chacha] '{user_request}' 작업을 시작합니다.")
        
        # 단계별 실행 결과 출력
        for event in self.app.stream(initial_state):
            for node_name, state in event.items():
                print(f"✅ [{node_name}] 단계 완료")
                if state.get("error_message"):
                    print(f"🚨 에러 발생: {state['error_message']}")
                    return
        
        print("🏁 모든 작업이 성공적으로 완료되었습니다.")

if __name__ == "__main__":
    chacha = ChachaEngine()
    
    print("\n" + "="*50)
    print(" 🤖 Chacha OS 시스템 부팅 완료")
    print("="*50)
    
    while True:
        # 1. 사용자에게 터미널에서 직접 입력을 받습니다.
        user_input = input("\n👑 리드 에이전트에게 지시할 내용을 입력하세요 (종료하려면 'q' 입력):\n>> ")
        
        # 2. 'q'를 누르면 프로그램을 깔끔하게 종료합니다.
        if user_input.lower() in ['q', 'quit', 'exit']:
            print("Chacha 시스템을 종료합니다. 수고하셨습니다!")
            break
            
        # 3. 아무것도 안 적고 엔터만 쳤을 경우 방어
        if not user_input.strip():
            print("지시사항이 비어있습니다. 다시 입력해주세요.")
            continue
            
        # 4. 입력받은 내용을 엔진으로 쏴줍니다!
        chacha.run(user_input)