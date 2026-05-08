import os
import json
import re
from typing import Dict, Any, Optional

# file_io.py 수정 제안
class WorkspaceManager:
    def __init__(self, workspace_root: str):
        self.workspace_root = os.path.abspath(workspace_root)
        # 기본 구조 외에 하위 에이전트 폴더 예시 추가
        self.base_dirs = ['lead', 'shared', 'agents/m-front', 'agents/m-admin', 'agents/m-back']
        for dir_path in self.base_dirs:
            os.makedirs(os.path.join(self.workspace_root, dir_path), exist_ok=True)

    def write_file(self, file_path: str, content: str) -> bool:
        # 경로 정규화 및 상위 디렉토리 존재 확인
        full_path = os.path.abspath(os.path.join(self.workspace_root, file_path))
        
        if not full_path.startswith(self.workspace_root):
            return False

        # 파일 생성 전 디렉토리가 없다면 생성 (유연성 확보)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True

    def parse_llm_response(self, raw_response: str) -> Optional[Dict[str, Any]]:
        """에이전트의 응답에서 [ACTION_OUTPUT] 태그 안의 JSON만 안전하게 추출합니다."""
        pattern = r"\[ACTION_OUTPUT\](.*?)\[/ACTION_OUTPUT\]"
        match = re.search(pattern, raw_response, re.DOTALL)
        
        if match:
            json_str = match.group(1).strip()
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"[Error] Chacha 에이전트의 JSON 형식이 깨졌습니다: {e}")
                return None
        else:
            print("[Error] ACTION_OUTPUT 태그를 찾을 수 없습니다. (에이전트 지시 불이행)")
            return None

    def read_file(self, file_path: str) -> Optional[str]:
        """지정된 경로의 파일을 읽어옵니다."""
        full_path = os.path.abspath(os.path.join(self.workspace_root, file_path))
        if not os.path.exists(full_path):
            return None
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()

    def write_file(self, file_path: str, content: str) -> bool:
        """지정된 경로에 파일을 생성합니다."""
        full_path = os.path.abspath(os.path.join(self.workspace_root, file_path))
        
        # 보안 가드레일: 지정된 workspace 밖으로 나가는 경로인지 확인
        if not full_path.startswith(self.workspace_root):
            print(f"[Security Alert] 에이전트가 허용되지 않은 경로 접근을 시도했습니다: {full_path}")
            return False

        # 파일 생성 전 하위 디렉토리가 없다면 자동 생성 (유연성 확보)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        try:
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[Success] 파일 생성 완료: {file_path}")
            return True
        except Exception as e:
            print(f"[Error] 파일 쓰기 실패: {e}")
            return False