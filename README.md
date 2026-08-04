# Smart Date Planner 🎯

AI 기반 스마트 데이트 코스 플래너 - 취향까지 저격하는 완벽한 데이트 코스를 추천받으세요!

## 📋 프로젝트 개요

Smart Date Planner는 Google Gemini AI와 Naver API를 활용하여 사용자의 취향에 맞는 맞춤형 데이트 코스를 추천하는 웹 애플리케이션입니다.

### 주요 기능

- 🤖 **AI 기반 코스 생성**: Google Gemini API를 활용한 지능형 데이트 코스 추천
- 🗺️ **실시간 지도 연동**: Naver Maps API를 통한 시각적 경로 표시
- 🔍 **장소 검증**: Naver Local Search API로 실제 존재하는 장소만 추천
- 🚗 **경로 최적화**: Naver Directions API를 통한 최적 이동 경로 계산
- 📍 **상세 정보**: 각 장소의 위치, 평점, 카테고리 정보 제공
- 📱 **반응형 디자인**: 모바일 및 데스크톱 환경 모두 지원

## 🛠️ 기술 스택

### Frontend
- **React 18** - UI 라이브러리
- **Vite** - 빌드 도구
- **Tailwind CSS** - 스타일링
- **Lucide React** - 아이콘
- **Naver Maps API** - 지도 표시

### Backend
- **FastAPI** - Python 웹 프레임워크
- **Google Gemini API** - AI 코스 생성
- **Naver Cloud Platform APIs**:
  - Local Search API - 장소 검증
  - Geocoding API - 주소 → 좌표 변환
  - Directions 5 API - 경로 계산

## 📦 설치 및 실행

### 사전 요구사항

- Node.js 18+ 
- Python 3.8+
- npm 또는 yarn
- pip

### 1. 저장소 클론

```bash
git clone <repository-url>
cd SDP
```

### 2. 환경 변수 설정

`.env.example` 파일을 복사하여 `.env` 파일을 생성하고 API 키를 입력하세요:

```bash
cp .env.example .env
```

#### API 키 발급 방법

1. **Google Gemini API Key**
   - [Google AI Studio](https://makersuite.google.com/app/apikey)에서 발급
   - `GEMINI_API_KEY`에 입력

2. **Naver Developers API** (Search API용)
   - [Naver Developers](https://developers.naver.com/apps)에서 애플리케이션 등록
   - 검색 API 사용 설정
   - `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET`에 입력

3. **Naver Cloud Platform API** (Maps, Geocoding, Directions용)
   - [Naver Cloud Platform](https://console.ncloud.com/)에서 프로젝트 생성
   - Maps, Geocoding, Directions 5 서비스 활성화
   - `VITE_NAVER_CLIENT_ID`, `VITE_NAVER_CLIENT_SECRET`에 입력
   - ⚠️ **중요**: 2024년부터 새로운 Maps API v3 형식 사용 (`ncpKeyId` 파라미터)
   - 자세한 내용: [NAVER_MAPS_UPDATE.md](docs/NAVER_MAPS_UPDATE.md)

### 3. Frontend 설정 및 실행

```bash
# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

Frontend는 `http://localhost:5173`에서 실행됩니다.

### 4. Backend 설정 및 실행

```bash
# 의존성 설치
pip install -r backend/requirements.txt

# 개발 서버 실행
uvicorn backend.main:app --reload
```

Backend API는 `http://localhost:8000`에서 실행됩니다.

또는 제공된 스크립트를 사용할 수 있습니다:

```bash
bash scripts/run_backend.sh
```

## 🚀 사용 방법

1. 브라우저에서 `http://localhost:5173` 접속
2. 데이트 정보 입력:
   - 지역 (예: 성수동, 연남동)
   - 동행인 (연인, 친구, 썸)
   - 선호 메뉴 (양식, 한식, 일식, 중식)
   - 못 먹는 음식 (선택사항)
   - 예산 (가성비, 보통, 럭셔리)
3. "맞춤 코스 생성하기" 버튼 클릭
4. AI가 생성한 데이트 코스 확인
5. 목록/지도 뷰 전환하며 코스 탐색
6. 각 장소를 네이버 지도 또는 카카오맵에서 바로 확인

## 📁 프로젝트 구조

```
SDP/
├── src/                      # Frontend 소스 코드
│   ├── components/          # React 컴포넌트
│   │   └── map/            # 지도 관련 컴포넌트
│   │       ├── KakaoMap.jsx         # Kakao 지도 컴포넌트
│   │       └── MapErrorBoundary.jsx # 지도 에러 처리
│   ├── services/           # API 서비스
│   │   └── api.js          # API 클라이언트
│   ├── App.jsx             # 메인 앱 컴포넌트
│   ├── main.jsx            # 앱 진입점
│   └── index.css           # 글로벌 스타일
├── backend/                 # Backend 소스 코드
│   ├── routers/            # API 라우터
│   │   └── courses.py      # 코스 생성 엔드포인트
│   ├── services/           # 비즈니스 로직
│   │   ├── ai/             # AI 관련 서비스
│   │   │   └── gemini_service.py   # Gemini AI 서비스
│   │   └── maps/           # 지도 API 서비스
│   │       ├── kakao_service.py    # Kakao API 서비스
│   │       ├── naver_service.py    # Naver API 서비스
│   │       └── place_search.py     # 장소 검색 서비스
│   ├── models.py           # 데이터 모델
│   ├── main.py             # FastAPI 앱
│   └── requirements.txt    # Python 의존성
├── tests/                   # 테스트 파일
│   ├── frontend/           # Frontend 테스트
│   │   ├── test_map.html
│   │   └── test_kakao_map.html
│   └── backend/            # Backend 테스트
│       ├── test_backend.py
│       └── debug_verification.py
├── scripts/                 # 유틸리티 스크립트
│   ├── setup.sh
│   ├── run_backend.sh
│   ├── list_models.js
│   └── list_models.py
├── docs/                    # 문서
│   ├── NAVER_MAPS_UPDATE.md
│   └── plan.pdf
├── index.html              # HTML 템플릿
├── package.json            # Node.js 의존성
├── vite.config.js          # Vite 설정
├── tailwind.config.js      # Tailwind CSS 설정
├── .env                    # 환경 변수 (git에 포함되지 않음)
├── .env.example            # 환경 변수 템플릿
└── README.md               # 프로젝트 문서
```

## 🔧 개발

### Frontend 빌드

```bash
npm run build
```

빌드된 파일은 `dist/` 폴더에 생성됩니다.

### Backend 테스트

```bash
# API 문서 확인
# http://localhost:8000/docs

# 특정 엔드포인트 테스트
python tests/backend/test_backend.py
```

## 🐛 문제 해결

### 지도가 표시되지 않는 경우

1. `.env` 파일에 `VITE_NAVER_CLIENT_ID`가 올바르게 설정되어 있는지 확인
2. Naver Cloud Platform에서 Maps API가 활성화되어 있는지 확인
3. 브라우저 콘솔에서 에러 메시지 확인
4. 페이지 새로고침

### API 요청 실패

1. Backend 서버가 실행 중인지 확인 (`http://localhost:8000`)
2. `.env` 파일의 모든 API 키가 올바른지 확인
3. CORS 설정 확인 (backend/main.py)
4. 네트워크 연결 확인

### 장소가 검증되지 않는 경우

1. Naver Developers API 키 확인
2. API 사용량 제한 확인
3. 검색어가 너무 모호하지 않은지 확인

## 📝 API 엔드포인트

### POST `/api/courses/generate`

데이트 코스를 생성합니다.

**Request Body:**
```json
{
  "location": "성수동",
  "partner": "연인",
  "foodCategory": "양식",
  "dislikedFood": "오이",
  "budget": "보통"
}
```

**Response:**
```json
{
  "title": "성수동 로맨틱 데이트",
  "description": "...",
  "totalTime": "4시간",
  "cost": "10만원",
  "steps": [...],
  "path": [[lng, lat], ...]
}
```

## 🤝 기여

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 라이선스

This project is licensed under the MIT License.

## 👥 개발자

- 개발자 이름

## 🙏 감사의 말

- Google Gemini API
- Naver Cloud Platform
- React & Vite Community
- FastAPI Community

## 📞 문의

프로젝트에 대한 질문이나 제안사항이 있으시면 이슈를 등록해주세요.

---

Made with ❤️ for better dates
