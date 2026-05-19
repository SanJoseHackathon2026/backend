AI 체형 스타일리스트 (Body Style AI)
전신 사진 한 장으로 체형을 분석하고, 맞춤 스타일링을 추천해주는 AI 서비스입니다.

프로젝트 구조
project/
├── main.py              # FastAPI 서버 진입점
├── routers/
│   └── analyze.py       # POST /analyze 엔드포인트
├── ai/
│   ├── vision.py        # AI① — MediaPipe 관절 추출 + 비율 계산
│   └── styling.py       # AI② — Gemini API 스타일링 추천
├── db/
│   └── supabase.py      # Supabase 연결 + 저장 로직
├── models/
│   └── schemas.py       # BodyRatios, StyleResult 데이터 클래스
├── frontend/
│   └── app.py           # Streamlit UI
├── .env                 # 환경변수 (API 키)
└── requirements.txt

기술 스택
역할기술백엔드 API 서버FastAPI관절 추출MediaPipe Pose이미지 처리OpenCV스타일링 추천Gemini API (gemini-1.5-flash)데이터베이스Supabase (PostgreSQL)파일 스토리지Supabase Storage인증Supabase Auth프론트엔드Streamlit

전체 흐름
사용자 (Streamlit)
    │
    │  POST /analyze  (multipart/form-data: image)
    ▼
FastAPI 서버 (main.py)
    │
    ├── 1. 이미지 검증       validate_image(img)
    │      전신 감지 여부, 다중 인물 여부, 해상도 체크
    │
    ├── 2. 관절 추출         extract_landmarks(img)
    │      MediaPipe Pose → 33개 관절 좌표
    │
    ├── 3. 비율 계산         calculate_ratios(landmarks)
    │      등신대, 상/하체 비율, 어깨/골반 비율, 다리 비율
    │
    ├── 4. 스타일링 추천     get_styling_advice(ratios)
    │      수치만 Gemini API에 텍스트로 전송
    │      → JSON 응답 파싱
    │
    └── 5. DB 저장           save_to_db(user_id, ratios, result)
           Supabase analyses 테이블에 저장
           이미지는 Supabase Storage에 저장

    │
    ▼
JSON 응답 → Streamlit 결과 화면 출력

핵심 함수 인터페이스
AI①과 AI②가 아래 인터페이스에 맞춰 구현합니다. 백엔드는 이 함수들을 그대로 호출합니다.
python# schemas.py
@dataclass
class BodyRatios:
    head_ratio: float          # 등신대 (예: 7.2)
    upper_ratio: float         # 상체 비율 % (예: 48.5)
    lower_ratio: float         # 하체 비율 % (예: 51.5)
    leg_ratio: float           # 다리 비율 % (예: 47.3)
    shoulder_hip_ratio: float  # 어깨/골반 비율 (예: 1.12)

@dataclass
class StyleResult:
    body_type: str             # 체형 유형 (예: "역삼각형")
    strengths: list[str]       # 장점
    tips: list[str]            # 추천 스타일
    avoid: list[str]           # 피할 스타일
python# vision.py — AI① 담당
def validate_image(image: np.ndarray) -> ValidationResult: ...
def extract_landmarks(image: np.ndarray) -> LandmarkData: ...
def calculate_ratios(landmarks: LandmarkData) -> BodyRatios: ...

# styling.py — AI② 담당
def get_styling_advice(ratios: BodyRatios) -> StyleResult: ...

API 명세
POST /analyze
이미지를 업로드하면 체형 분석 결과를 반환합니다.
Request
Content-Type: multipart/form-data
Authorization: Bearer <supabase_jwt>

image: File (JPG/PNG, 최대 10MB)
Response 200
json{
  "analysis_id": "uuid",
  "head_ratio": 7.2,
  "upper_ratio": 48.5,
  "lower_ratio": 51.5,
  "leg_ratio": 47.3,
  "shoulder_hip_ratio": 1.12,
  "body_type": "역삼각형",
  "strengths": ["어깨가 넓어 상체가 강인해 보임"],
  "tips": ["와이드 팬츠", "하이웨이스트", "A라인 스커트"],
  "avoid": ["어깨 패드", "보트넥"],
  "image_url": "https://supabase.storage/.../image.jpg"
}
에러 코드
코드원인400전신 미감지 — "발끝까지 나오게 다시 찍어주세요"400다중 인물 — "1명만 나오게 찍어주세요"413파일 크기 초과 — "10MB 이하만 가능합니다"422형식 오류 — "JPG, PNG만 지원합니다"500서버 오류 — "다시 시도해주세요"

데이터베이스
profiles 테이블
sqlCREATE TABLE profiles (
    id         UUID PRIMARY KEY REFERENCES auth.users(id),
    height_cm  FLOAT,
    weight_kg  FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);
analyses 테이블
sqlCREATE TABLE analyses (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id            UUID REFERENCES profiles(id),
    created_at         TIMESTAMP DEFAULT NOW(),
    image_path         TEXT,
    head_ratio         FLOAT,
    upper_ratio        FLOAT,
    lower_ratio        FLOAT,
    leg_ratio          FLOAT,
    shoulder_hip_ratio FLOAT,
    body_type          TEXT,
    ai_result          JSONB
);

환경변수 (.env)
GEMINI_API_KEY=your_gemini_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key

실행 방법
bash# 의존성 설치
pip install fastapi uvicorn mediapipe opencv-python google-generativeai supabase streamlit

# 백엔드 서버 실행
uvicorn main:app --reload --port 8000

# 프론트엔드 실행 (별도 터미널)
streamlit run frontend/app.py

팀 역할
역할담당 파일백엔드main.py, routers/analyze.py, db/supabase.pyAI①ai/vision.py — MediaPipe 관절 추출 + 비율 계산AI②ai/styling.py — Gemini API 프롬프트 + 파싱프론트/디자인frontend/app.py — Streamlit UI

주의사항

이미지는 백엔드 안에서만 처리됩니다. Gemini API에는 수치(텍스트)만 전송합니다.
DB 저장은 AI 분석 완료 직후 실행합니다. 결과 화면 출력 전에 저장해야 데이터 유실을 방지합니다.
MediaPipe 처리 전 이미지를 최대 640px로 리사이즈합니다. 속도 최적화를 위해 필수입니다.
ai_result 컬럼은 JSONB로 저장합니다. 프롬프트 변경 시 스키마 수정 없이 유연하게 대응 가능합니다