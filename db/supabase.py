import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

_url: str = os.environ.get("SUPABASE_URL", "")
_key: str = os.environ.get("SUPABASE_KEY", "")

_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        if not _url or not _key:
            raise RuntimeError(".env에 SUPABASE_URL, SUPABASE_KEY를 설정해주세요")
        _client = create_client(_url, _key)
    return _client


if __name__ == "__main__":
    print("환경변수 로딩 완료")
    print(f"SUPABASE_URL 설정: {'O' if _url else 'X'}")
    print(f"SUPABASE_KEY 설정: {'O' if _key else 'X'}")
