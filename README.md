# Smart Date Planner 🎯

AI 기반 스마트 데이트 코스 플래너

## 📁 프로젝트 구조

```
SDP/
├── frontend/          # React + Vite 앱
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── backend/           # FastAPI 서버
│   ├── routers/
│   ├── services/
│   └── main.py
└── docs/              # 문서
```

## 🚀 빠른 시작

### 1. 환경 변수 설정
```bash
cp .env.example .env
# .env 파일에 API 키 입력
```

### 2. Frontend 실행
```bash
cd frontend
npm install
npm run dev
# http://localhost:5173
```

### 3. Backend 실행
```bash
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload
# http://localhost:8000
```

## 🛠️ 기술 스택

| Frontend | Backend |
|----------|---------|
| React 18 | FastAPI |
| Vite | OpenAI GPT-4o |
| Tailwind CSS | Kakao/Naver API |
| Kakao Maps | Google Gemini |

## 📝 주요 기능

- 🤖 AI 기반 데이트 코스 추천
- 🗺️ 실시간 지도 연동 (Kakao Maps)
- 🔍 실제 장소 검증 (Naver Search)
- 🚗 경로 최적화 (도보/차량/대중교통)
- 🎭 문화행사 통합

## 📄 라이선스

MIT License
