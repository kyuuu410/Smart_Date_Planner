# 오늘!뭐해? Android 우선 완성형 앱 출시 정리서

작성일: 2026-04-24  
수정일: 2026-05-14  
목적: `오늘!뭐해?`를 포트폴리오 데모가 아니라 실제 출시 가능한 Android 우선 완성형 서비스로 만들기 위한 제품, 기능, 기술, API, 운영 기준을 한 문서에 고정한다. iOS는 후속 확장 대상으로 두되, 데이터 모델과 백엔드 구조는 iOS 확장을 막지 않게 설계한다.

## 1. 서비스 정체성

### 1.1 서비스명

`오늘!뭐해?`

### 1.2 한 줄 정의

`오늘!뭐해?`는 오늘 데이트 코스를 빠르게 정해주고, 사람들이 직접 다녀온 코스를 사진과 후기로 공유하는 데이트 코스 추천 커뮤니티 서비스다.

### 1.3 핵심 포지셔닝

AI가 데이트 코스를 추천하고, 사람들이 검증한 실제 코스를 같이 볼 수 있는 서비스.

### 1.4 시작 범위

처음부터 넓은 외출 추천 서비스로 시작하지 않는다. v1의 본질은 데이트 플래너다.

- v1 본질: 데이트 코스 추천
- v1 브랜드: `오늘!뭐해?`
- v1 포지셔닝: 데이트부터 시작하는 약속 추천 서비스
- 확장 방향: 친구 약속, 혼자 나들이, 가족 외출, 지역 기반 놀거리 추천

### 1.5 타깃 사용자

- 오늘 저녁이나 주말 데이트 장소를 빠르게 정하고 싶은 20~30대
- 매번 식당, 카페, 놀거리를 따로 검색하는 것이 귀찮은 사용자
- 실패 확률이 낮은 검증된 코스를 보고 싶은 사용자
- 인스타그램처럼 사진 기반으로 코스를 탐색하는 데 익숙한 사용자
- 지도에서 동선과 거리까지 한 번에 보고 싶은 사용자

### 1.6 해결하는 문제

- 어디 갈지 정하는 데 시간이 오래 걸린다.
- 식당, 카페, 활동 장소를 따로 검색해야 한다.
- 장소는 좋아 보여도 동선이 나쁜 경우가 많다.
- 예산을 넘는 코스가 추천될 수 있다.
- 실제로 다녀온 사람의 사진과 후기가 부족하면 신뢰가 낮다.
- 데이트 코스를 저장하고 공유하는 흐름이 분산되어 있다.

### 1.7 핵심 가치

- 빠른 결정: 지역, 예산, 분위기만 넣으면 코스를 바로 받는다.
- 실행 가능성: 장소, 비용, 이동 시간, 지도 동선을 함께 제공한다.
- 신뢰: 공개 피드의 사진, 짧은 후기, 좋아요, 저장 수로 검증한다.
- 감성: 귀여운 캐릭터가 지도와 코스 상태를 안내한다.
- 확장성: 추천받은 코스를 공개하고, 다른 사용자가 따라가며 커뮤니티가 성장한다.

## 2. 제품 원칙

### 2.1 최종본 지향

처음부터 모든 기능을 다 넣는다는 뜻이 아니다. 나중에 버릴 구조로 만들지 않는다는 뜻이다.

- 로그인, 저장, 공개 피드, 사진, 댓글, 좋아요, 신고, 관리자 기능까지 확장 가능한 구조로 설계한다.
- 빠른 데모용 임시 데이터 구조를 서비스 핵심 모델로 굳히지 않는다.
- 외부 API 키와 비용 통제, 장애 fallback을 초기부터 고려한다.
- 커뮤니티와 UGC가 들어가므로 Google Play 정책, 신고/차단, 데이터 삭제 요구사항을 초기 설계에 반영한다.

### 2.2 Android 우선, iOS 후속 확장

1차 출시는 Android 앱을 기준으로 준비한다. iOS는 후속 확장으로 두지만, API, DB, 이미지 저장소, 알림, 딥링크 설계는 Android 전용으로 잠그지 않는다.

- 첫 화면부터 모바일 사용성을 기준으로 설계한다.
- 지도는 WebView보다 Android 네이티브 지도 SDK 또는 네이티브 브릿지 기반 지도를 우선 검토한다.
- 카메라/갤러리, 위치 권한, 푸시 알림, 딥링크, 공유 시트 등 Android 네이티브 기능을 제품 흐름에 포함한다.
- 웹은 운영자/관리자 도구와 공유 랜딩 페이지 중심으로 후순위 처리한다.
- iOS는 Android 1차 완성본 출시 이후 같은 백엔드와 데이터 모델을 기반으로 확장한다.

### 2.3 완성형 1차 출시 기준

1차 출시를 단순 체험판으로 보지 않는다. Android 첫 버전부터 사용자가 실제로 추천받고, 저장하고, 공유하고, 공개 피드에 올리고, 다른 사람의 코스를 따라갈 수 있는 완성형 앱으로 만든다.

1차 출시 포함 범위:

- AI 데이트 코스 추천
- 장소 검색과 좌표 검증
- 경로 계산과 지도 표시
- 캐릭터 지도 마커
- 코스 저장
- 코스 공유
- 로그인
- 공개 코스 피드
- 사진 업로드
- 짧은 후기/댓글
- 좋아요
- 북마크
- 이 코스 따라가기
- 신고/숨김/차단
- 관리자 최소 기능
- 푸시 알림 기본 구조
- 에러/분석 로그
- Google Play 출시 정책 대응

### 2.4 추천 앱이 아니라 코스 네트워크

단순히 AI가 코스를 생성하는 앱으로 끝내면 약하다. 서비스의 핵심은 추천과 커뮤니티가 서로 강화되는 구조다.

핵심 루프:

`코스 추천받기 -> 지도에서 확인 -> 저장/공유 -> 다녀온 사진 올리기 -> 공개 피드 노출 -> 좋아요/댓글/저장 -> 다른 사람이 따라가기`

이 구조가 `오늘!뭐해?`의 서비스 핵심이다.

## 3. 브랜드와 카피

### 3.1 메인 메시지

오늘 데이트 뭐하지?

### 3.2 서브 카피

지역, 예산, 분위기만 고르면 식사, 카페, 놀거리까지 이어지는 오늘 코스를 추천해드려요.

### 3.3 보조 문구

예상 시간, 예상 비용, 지도 동선까지 한 번에 확인하세요.

### 3.4 CTA

- 지금 코스 추천받기
- 인기 코스 보기
- 이 코스 따라가기
- 내 코스로 저장
- 다녀온 코스 올리기

### 3.5 톤

- 가볍고 친근하지만 유아틱하지 않게 간다.
- 데이트 서비스이므로 결정 부담을 줄이는 말투를 쓴다.
- 캐릭터 말풍선은 기능 정보를 전달해야 한다.
- 과한 설명 문구보다 바로 실행 가능한 UI를 우선한다.

## 4. 핵심 기능

### 4.1 AI 데이트 코스 추천

사용자가 입력한 조건을 바탕으로 식사, 카페, 활동 장소가 이어지는 코스를 추천한다.

입력값:

- 지역
- 날짜 또는 오늘/이번 주말
- 시간대
- 동행 유형
- 예산
- 선호 음식
- 못 먹는 음식
- 분위기
- 활동 취향
- 실내/실외 선호
- 이동수단

출력값:

- 코스 3개
- 코스 제목
- 한 줄 설명
- 장소 2~3개
- 장소별 카테고리
- 장소별 예상 비용
- 총 예상 비용
- 총 예상 시간
- 이동 거리
- 이동 시간
- 지도 동선
- 추천 이유
- 주의점

필수 조건:

- AI 결과는 반드시 구조화된 JSON으로 받는다.
- AI가 만든 장소명을 그대로 믿지 않고 장소 검색 API로 검증한다.
- 폐업 가능성, 좌표 누락, 지나치게 먼 동선, 예산 초과를 걸러낸다.
- API 장애 시 기본 추천 코스 fallback을 제공한다.

### 4.2 지도와 캐릭터 마커

`오늘!뭐해?`의 차별점은 지도 위 캐릭터 안내다. 캐릭터는 장식이 아니라 정보 전달 도구로 사용한다.

캐릭터 역할:

- 식당 캐릭터: 음식, 예산, 대기 가능성 안내
- 카페 캐릭터: 분위기, 디저트, 사진 포인트 안내
- 활동 캐릭터: 전시, 산책, 영화, 놀거리 안내
- 길잡이 캐릭터: 이동 시간, 거리, 동선 품질 안내
- 메인 캐릭터: 코스 전체 요약과 상태 안내

지도 표현:

- 장소별 캐릭터 마커
- 코스 순서 번호
- 이동 경로 라인
- 이동수단별 라인 스타일
- 선택한 장소의 말풍선
- 동선 좋은 코스 뱃지
- 예산 초과 경고
- 비 오는 날 실내 추천 안내
- 너무 긴 도보 이동 경고

캐릭터 상태 예시:

- 예산 초과: 당황한 표정
- 동선 좋음: 웃는 표정
- 이동 길음: 조심스럽게 안내
- 비 오는 날: 우산 또는 실내 추천 상태
- 인기 코스: 반응 많은 코스 안내
- 감성 코스: 사진 포인트 강조

### 4.3 코스 상세

코스 상세는 사용자가 실제로 갈지 결정하는 화면이다.

포함 정보:

- 코스 대표 이미지
- 지도
- 장소 리스트
- 장소별 상세 정보
- 총 예상 비용
- 총 예상 시간
- 이동 거리
- 이동수단
- 추천 이유
- 캐릭터 요약
- 저장 버튼
- 공유 버튼
- 외부 지도 열기
- 이 코스 따라가기

장소 상세:

- 장소명
- 카테고리
- 주소
- 좌표
- 예상 가격
- 영업 상태가 가능하면 표시
- 외부 지도 링크
- 관련 사진
- 사용자 후기

### 4.4 저장과 공유

비로그인 상태에서도 추천은 가능해야 한다. 저장, 공개, 좋아요, 댓글은 로그인 이후 가능하게 한다.

저장:

- 내 저장 코스 목록
- 최근 본 코스
- 공개하지 않은 개인 코스
- 공개한 코스

공유:

- Android 공유 시트
- 카카오톡 공유 고려
- 링크 공유
- 공유용 웹 랜딩 페이지
- 대표 이미지 썸네일
- 코스 제목과 핵심 정보 노출

### 4.5 공개 코스 피드

커뮤니티는 인스타그램 복제가 아니라 데이트 코스 피드로 만든다.

피드 카드 정보:

- 대표 사진
- 코스 제목
- 지역
- 장소 2~3개
- 예상 비용
- 예상 시간
- 태그
- 좋아요 수
- 댓글 수
- 저장 수
- 따라가기 버튼

피드 정렬:

- 최신순
- 인기순
- 내 주변순
- 저장 많은 순
- 오늘 가기 좋은 순

피드 필터:

- 지역
- 예산
- 분위기
- 실내
- 비오는 날
- 가성비
- 기념일
- 사진맛집
- 조용한
- 활동형
- 산책
- 전시
- 영화

### 4.6 사진 업로드

사진 업로드는 초반부터 넣는다. 데이트 코스 서비스는 사진이 있어야 피드가 살아난다.

기능:

- 코스 공개 시 사진 1~5장 업로드
- 대표 사진 선택
- 이미지 압축
- 썸네일 생성
- 민감 콘텐츠 신고
- 삭제 기능
- 업로드 실패 재시도

운영 기준:

- 원본 이미지는 과도하게 크게 저장하지 않는다.
- 앱에는 최적화된 리사이즈 이미지를 우선 노출한다.
- 공개 이미지에는 신고 기능이 반드시 있어야 한다.
- 사진 삭제 시 저장소 파일과 DB 상태를 함께 처리한다.

### 4.7 댓글과 짧은 후기

댓글은 관심을 끄는 기능이지만 운영 부담이 크다. 자유 게시판형 댓글보다 짧은 후기 중심으로 시작한다.

v1 댓글 기준:

- 100~200자 제한
- 코스에 대한 짧은 후기
- 댓글 좋아요는 후순위
- 대댓글은 후순위
- 신고 기능 필수
- 삭제 기능 필수
- 차단 기능 고려

빠른 반응 버튼:

- 가고싶다
- 분위기 좋다
- 가성비 좋다
- 동선 좋다
- 사진 잘 나와요
- 기념일 추천
- 생각보다 비쌈
- 대기 있었음

### 4.8 좋아요, 북마크, 따라가기

좋아요:

- 피드 확산 지표
- 인기 코스 랭킹에 사용

북마크:

- 사용자의 실제 의향 지표
- 추천 품질 개선에 사용

이 코스 따라가기:

- 공개 코스를 내 조건에 맞게 복사
- 예산, 날짜, 출발 위치에 맞춰 재계산
- 원본 코스와 파생 코스를 연결해 분석 가능하게 한다.

### 4.9 프로필

프로필은 커뮤니티 신뢰를 만든다.

포함 정보:

- 닉네임
- 프로필 이미지
- 공개한 코스
- 저장한 코스
- 받은 좋아요
- 후기 수
- 신고/차단 상태

초기에는 팔로우 기능을 필수로 넣지 않는다. 팔로우는 커뮤니티가 충분히 생긴 뒤 추가한다.

### 4.10 신고, 숨김, 차단

사진과 댓글이 들어가면 신고/숨김/차단은 필수다.

기능:

- 게시물 신고
- 사진 신고
- 댓글 신고
- 사용자 차단
- 신고 사유 선택
- 관리자 검토 상태
- 임시 숨김 처리
- 반복 신고 사용자 제한

신고 사유:

- 부적절한 사진
- 욕설/비방
- 광고/스팸
- 개인정보 노출
- 장소와 무관한 내용
- 허위 정보
- 기타

## 5. Android 앱 화면 구조

### 5.1 필수 화면

- 스플래시
- 홈
- 추천 조건 입력
- 추천 생성 로딩
- 추천 결과 비교
- 코스 상세
- 지도 상세
- 공개 피드
- 코스 작성/공개
- 사진 업로드
- 댓글/후기
- 내 저장 코스
- 프로필
- 로그인/회원가입
- 알림
- 설정
- 신고하기
- 약관/개인정보처리방침

### 5.2 홈

목적: 바로 코스를 추천받게 한다.

구성:

- 지역 선택
- 예산 선택
- 분위기 선택
- 활동 선택
- 오늘/이번 주말 선택
- 추천받기 버튼
- 인기 코스 일부

### 5.3 추천 결과

목적: 사용자가 세 코스 중 하나를 빠르게 고르게 한다.

구성:

- 코스 3개 비교 카드
- 예상 비용
- 예상 시간
- 이동 거리
- 대표 장소
- 대표 이미지
- 캐릭터 요약
- 상세 보기
- 저장

### 5.4 코스 상세

목적: 실제 이동 가능한 계획으로 보여준다.

구성:

- 지도
- 캐릭터 마커
- 장소 순서
- 이동 경로
- 비용/시간 요약
- 장소별 상세 정보
- 외부 지도 열기
- 공유
- 따라가기

### 5.5 피드

목적: 다른 사람이 다녀온 코스를 탐색하게 한다.

구성:

- 코스 카드 리스트
- 필터
- 인기/최신/내 주변 정렬
- 좋아요
- 저장
- 댓글 수
- 따라가기

### 5.6 코스 공개

목적: 추천받거나 다녀온 코스를 커뮤니티에 올리게 한다.

구성:

- 코스 선택
- 사진 업로드
- 대표 사진 선택
- 짧은 후기
- 태그 선택
- 공개/비공개
- 업로드 전 약관 동의 확인

### 5.7 프로필

목적: 내가 만든 코스와 저장한 코스를 관리한다.

구성:

- 닉네임
- 프로필 이미지
- 공개 코스
- 저장 코스
- 댓글/후기
- 계정 설정
- 차단 사용자 관리

## 6. 데이터 모델 초안

최종 구조를 고려한 기본 테이블 초안이다. 실제 구현 시 Supabase/PostgreSQL 또는 별도 FastAPI + PostgreSQL 기준으로 정리한다.

### 6.1 users

- id
- email
- provider
- nickname
- profile_image_url
- bio
- created_at
- updated_at
- deleted_at
- is_admin
- status

### 6.2 courses

- id
- owner_user_id
- title
- description
- region
- date_type
- companion_type
- vibe
- budget_min
- budget_max
- total_estimated_cost
- total_estimated_minutes
- total_distance_meters
- transport_mode
- visibility
- source_type
- original_course_id
- like_count
- bookmark_count
- comment_count
- report_count
- created_at
- updated_at

### 6.3 course_steps

- id
- course_id
- sequence
- step_type
- place_id
- title
- description
- estimated_cost
- estimated_minutes
- created_at

### 6.4 places

- id
- external_provider
- external_place_id
- name
- category
- address
- road_address
- latitude
- longitude
- phone
- map_url
- image_url
- price_level
- verified_at
- created_at
- updated_at

### 6.5 course_routes

- id
- course_id
- from_step_id
- to_step_id
- transport_mode
- distance_meters
- duration_seconds
- encoded_polyline_or_geojson
- provider
- created_at

### 6.6 course_media

- id
- course_id
- user_id
- storage_path
- thumbnail_url
- original_url
- width
- height
- display_order
- is_cover
- moderation_status
- created_at
- deleted_at

### 6.7 likes

- id
- user_id
- target_type
- target_id
- created_at

### 6.8 bookmarks

- id
- user_id
- course_id
- created_at

### 6.9 comments

- id
- user_id
- course_id
- body
- status
- like_count
- report_count
- created_at
- updated_at
- deleted_at

### 6.10 reactions

- id
- user_id
- course_id
- reaction_type
- created_at

### 6.11 reports

- id
- reporter_user_id
- target_type
- target_id
- reason
- detail
- status
- reviewed_by
- reviewed_at
- created_at

### 6.12 blocks

- id
- blocker_user_id
- blocked_user_id
- created_at

### 6.13 notifications

- id
- user_id
- type
- title
- body
- data
- read_at
- created_at

### 6.14 ai_recommendation_logs

- id
- user_id
- request_hash
- input_summary
- output_summary
- model
- token_usage
- cost_estimate
- status
- created_at

## 7. 백엔드 API 초안

모바일 앱은 백엔드를 통해 외부 API를 호출해야 한다. API 키를 앱에 직접 넣지 않는다.

### 7.1 Auth

- `POST /auth/session`
- `GET /me`
- `PATCH /me`
- `DELETE /me`

### 7.2 Recommendations

- `POST /recommendations/courses`
- `GET /recommendations/{id}`
- `POST /recommendations/{id}/regenerate`

### 7.3 Courses

- `GET /courses/{id}`
- `POST /courses`
- `PATCH /courses/{id}`
- `DELETE /courses/{id}`
- `POST /courses/{id}/publish`
- `POST /courses/{id}/unpublish`
- `POST /courses/{id}/follow`

### 7.4 Feed

- `GET /feed`
- `GET /feed/popular`
- `GET /feed/nearby`
- `GET /feed/search`

### 7.5 Social

- `POST /courses/{id}/like`
- `DELETE /courses/{id}/like`
- `POST /courses/{id}/bookmark`
- `DELETE /courses/{id}/bookmark`
- `GET /courses/{id}/comments`
- `POST /courses/{id}/comments`
- `DELETE /comments/{id}`
- `POST /courses/{id}/reactions`

### 7.6 Media

- `POST /media/upload-url`
- `POST /courses/{id}/media`
- `PATCH /media/{id}`
- `DELETE /media/{id}`

### 7.7 Reports

- `POST /reports`
- `GET /admin/reports`
- `PATCH /admin/reports/{id}`

### 7.8 Places and Routes

- `GET /places/search`
- `GET /places/{id}`
- `POST /routes/calculate`

## 8. 외부 API 및 서비스 사용 계획

Android 우선 출시 기준으로 필요한 외부 API와 서비스다. 비용, 호출 제한, 약관, 상업 이용 가능 여부는 실제 가입 시점에 다시 확인해야 한다. iOS 확장을 고려해 백엔드 API와 데이터 모델은 플랫폼 중립적으로 유지한다.

### 8.1 지도 SDK

1순위 후보: Kakao Maps Android SDK

- 용도: Android 앱 지도 표시, 캐릭터 마커, 라벨, 경로 라인, 카메라 이동
- 이유: 현재 프로젝트가 Kakao 지도 컴포넌트와 Kakao 경로 서비스 쪽으로 일부 구현되어 있어 전환 비용이 낮다.
- 확인 사항: Android SDK v2 적용, 앱 키 등록, 패키지명/SHA 키 설정, 무료 한도와 과금 조건
- 공식 문서: https://apis.map.kakao.com/android/documentation/

대안 후보: NAVER Map Android SDK

- 용도: Android 앱 지도 표시, 마커, 오버레이, 위치 표시, 경로 시각화
- 이유: 국내 지도 품질과 장소 인지도가 높고, Android SDK 문서가 잘 정리되어 있다.
- 확인 사항: Naver Cloud Maps 키 발급, 지도 SDK 과금, 기존 Kakao 기반 코드와의 통합 비용
- 공식 문서: https://navermaps.github.io/android-map-sdk/guide-en/

결정 기준:

- Android 네이티브 SDK 지원 품질
- 커스텀 마커/라벨/경로 라인 표현 자유도
- 장소 검색/경로 API와의 결합성
- 비용과 호출 제한
- 운영 중 장애 대응 가능성

권장 결정:

초기 Android 1차 완성본은 Kakao Maps Android SDK를 우선 검토한다. Naver는 장소 검증 또는 검색 보조 API로 활용 가능성을 열어둔다. iOS 확장 시 Kakao Maps iOS SDK 또는 대체 지도 SDK를 별도 검토한다.

### 8.2 장소 검색과 좌표 변환

필수 후보: Kakao Local API

- 용도: 키워드 장소 검색, 카테고리 검색, 주소-좌표 변환, 좌표-주소 변환
- 사용 위치: 백엔드
- 이유: 추천된 장소명을 실제 장소와 좌표로 검증해야 한다.
- 공식 문서: https://developers.kakao.com/docs/latest/en/local/dev-guide

보조 후보: Naver Search Local API

- 용도: 네이버 지역 서비스에 등록된 업체/기관 검색
- 사용 위치: 백엔드
- 이유: 장소명 검증, 카테고리/주소 보완, 블로그 리뷰 기반 인기 신호 참고
- 주의: 하루 호출 한도와 결과 개수 제한 확인 필요
- 공식 문서: https://developers.naver.com/docs/serviceapi/search/local/local.md

보조 후보: Naver Cloud Geocoding API

- 용도: 주소를 좌표로 변환
- 사용 위치: 백엔드
- 이유: Naver 검색 결과를 지도 좌표로 정규화할 때 사용 가능
- 공식 문서: https://guide.ncloud-docs.com/docs/en/maps-geocoding-api

권장 결정:

Kakao Local API를 기본으로 사용하고, Naver Local Search는 장소 검증 보조와 리뷰/인지도 신호로 사용한다.

### 8.3 경로 계산

필수 후보: Kakao Mobility Directions API

- 용도: 차량/도보/자전거 등 이동 경로, 거리, 시간 계산
- 사용 위치: 백엔드
- 이유: 코스 추천의 핵심은 장소 자체보다 동선 품질이다.
- 확인 사항: 도보 경로 지원 범위, 과금, 상업 이용 조건, 호출 제한
- 공식 문서: https://developers.kakaomobility.com/affiliate-en/navi-api/directions.html

대안 후보: Naver Directions API

- 용도: 경로 계산
- 사용 위치: 백엔드
- 이유: Naver 지도 SDK를 선택할 경우 경로 API도 Naver 쪽으로 맞추는 것이 단순하다.
- 확인 사항: 신규 Maps 서비스 기준 문서, 과금, 인증 방식

권장 결정:

지도 SDK와 경로 API 제공사를 최대한 맞춘다. v1에서 Kakao Maps를 쓰면 Kakao Mobility Directions를 우선 검토한다.

### 8.4 AI 추천

필수 후보: OpenAI API

- 용도: 사용자 조건을 기반으로 코스 컨셉, 장소 카테고리, 설명, 추천 이유 생성
- 사용 위치: 백엔드
- 사용 방식: Responses API 또는 구조화 출력 지원 모델
- 이유: 추천 결과를 JSON으로 고정해 후처리와 검증을 쉽게 만든다.
- 공식 문서: https://platform.openai.com/docs/api-reference/responses

대안 후보: Google Gemini API

- 용도: AI 코스 생성
- 사용 위치: 백엔드
- 이유: 현재 프로젝트 README에는 Gemini 기반 설명이 남아 있다.
- 결정 필요: OpenAI와 Gemini를 동시에 운영하지 않는다.

권장 결정:

v1은 AI 제공자를 하나로 고정한다. 현재 코드가 OpenAI 서비스 쪽으로 바뀌어 있으므로 OpenAI 기준으로 정리하고, Gemini 흔적은 제거하거나 별도 실험 브랜치로 분리한다.

AI 응답 원칙:

- 장소명 직접 생성보다 카테고리/컨셉 생성에 집중시킨다.
- 실제 장소는 장소 검색 API로 찾는다.
- JSON schema를 고정한다.
- 실패 시 fallback 코스를 반환한다.
- 사용자 입력과 AI 출력 로그를 비용/품질 분석용으로 저장한다.

### 8.5 문화/전시/행사 정보

후보: 문화포털/공공데이터 문화 정보 API

- 용도: 전시, 공연, 행사, 문화시설 정보 추천
- 사용 위치: 백엔드
- 이유: 데이트 활동 코스의 차별화를 만들 수 있다.
- 공식 문서 예시: https://www.data.go.kr/en/data/15138937/openapi.do

권장 사용:

v1 필수는 아니다. 전시/공연 코스를 강화하는 v1.5 기능으로 둔다. 단, 현재 프로젝트에 문화 API 코드가 있으므로 제거하지 말고 안정화 후보로 남긴다.

### 8.6 날씨 API

후보: 기상청 단기예보 조회서비스

- 용도: 비 오는 날 실내 코스 우선 추천, 야외 활동 경고, 날씨 기반 캐릭터 상태
- 사용 위치: 백엔드
- 이유: 오늘 갈 코스를 추천하는 서비스에서 날씨는 추천 품질에 직접 영향을 준다.
- 공식 문서 예시: https://www.data.go.kr/en/data/15084084/openapi.do

권장 사용:

v1.5 또는 v2에서 도입한다. 다만 비/폭염/한파처럼 코스 품질에 큰 영향을 주는 조건은 빠르게 붙일 가치가 있다.

### 8.7 인증과 DB

후보: Supabase

- 용도: PostgreSQL, Auth, Row Level Security, Storage, Edge Functions
- Android/Kotlin 문서: https://supabase.com/docs/guides/getting-started/quickstarts/kotlin
- Storage 업로드 문서: https://supabase.com/docs/reference/kotlin/storage-from-upload

장점:

- PostgreSQL 기반이라 서비스 데이터 모델링에 유리하다.
- Auth, DB, Storage를 한 번에 시작할 수 있다.
- 사진 업로드와 공개 피드 1차 완성본을 빠르게 만들 수 있다.

주의:

- Kotlin 클라이언트는 커뮤니티 라이브러리 기반인 부분을 확인해야 한다.
- 핵심 비즈니스 로직은 클라이언트가 아니라 백엔드에서 처리하는 것이 안전하다.

권장 결정:

초기 속도를 위해 Supabase PostgreSQL/Auth/Storage를 우선 검토한다. 단, 백엔드는 FastAPI를 유지해 외부 API 호출, AI 호출, 추천 로직, 권한 검증을 서버에서 처리한다.

### 8.8 이미지 저장소

후보:

- Supabase Storage
- AWS S3
- Cloudflare R2

v1 권장:

Supabase를 DB/Auth로 쓴다면 Supabase Storage를 같이 사용한다.

필수 요구:

- 업로드 전 이미지 압축
- 썸네일 생성
- 공개/비공개 접근 제어
- 신고된 이미지 숨김
- 삭제 시 저장소 파일 정리
- 업로드 용량 제한

### 8.9 푸시 알림

후보: Firebase Cloud Messaging

- 용도: 댓글, 좋아요, 저장, 인기 코스, 운영 공지 알림
- Android 공식 문서: https://firebase.google.com/docs/cloud-messaging/android/get-started

권장 사용:

Android 앱 출시 기준으로 FCM은 사실상 표준 선택이다.

초기 알림:

- 내 코스에 좋아요
- 내 코스에 댓글
- 저장한 코스 리마인드
- 주말 인기 코스 추천
- 신고 처리 결과

### 8.10 앱 분석

후보: Google Analytics for Firebase

- 용도: 추천 생성 수, 코스 저장률, 피드 클릭률, 사진 업로드율, 공유율, 재방문율 측정
- 공식 문서: https://firebase.google.com/docs/analytics

필수 이벤트:

- app_open
- recommendation_start
- recommendation_success
- recommendation_fail
- course_detail_view
- course_save
- course_share
- course_publish
- feed_view
- feed_like
- feed_bookmark
- comment_create
- photo_upload
- follow_course

### 8.11 에러 모니터링

후보:

- Sentry
- Firebase Crashlytics

권장:

Android 앱 크래시는 Firebase Crashlytics 또는 Sentry로 잡고, 백엔드 예외는 Sentry로 잡는 구성이 좋다.

필수 수집:

- 앱 크래시
- API 실패
- 지도 SDK 오류
- 이미지 업로드 실패
- AI 추천 실패
- 외부 API timeout

### 8.12 딥링크와 공유

후보:

- Android App Links
- Firebase Dynamic Links 대체 설계 필요
- 자체 웹 공유 링크

필수 요구:

- 공유 링크를 누르면 앱이 있으면 앱으로 이동한다.
- 앱이 없으면 웹 랜딩 페이지를 보여준다.
- 웹 랜딩에서 Google Play 설치로 연결한다.
- 코스 대표 이미지와 제목이 메신저 미리보기로 노출되어야 한다.

### 8.13 Google Play 정책 관련

사진과 댓글이 들어가면 UGC 앱으로 취급된다. Google Play 정책 대응이 필수다.

참고 문서:

- UGC 정책: https://support.google.com/googleplay/android-developer/answer/9876937
- AI 생성 콘텐츠 정책: https://support.google.com/googleplay/android-developer/answer/14094294
- Data safety 작성: https://support.google.com/googleplay/android-developer/answer/10787469
- 개인정보처리방침 요구: https://support.google.com/googleplay/android-developer/answer/16549787

필수 대응:

- 이용약관 동의
- 개인정보처리방침
- UGC 정책 고지
- 사진/댓글 신고 기능
- 사용자 차단 기능
- 부적절 콘텐츠 금지 기준
- 관리자 검토 기능
- 계정 삭제
- 데이터 삭제 요청 처리
- 위치/사진/알림 권한 사용 목적 고지
- Google Play Data safety 섹션 작성

## 9. 기술 아키텍처 권장안

### 9.1 Android 앱

권장:

- Kotlin
- Jetpack Compose
- MVVM 또는 MVI 계열 상태 관리
- Retrofit/Ktor HTTP 클라이언트
- Coil 이미지 로딩
- Kakao Maps Android SDK 또는 Naver Map Android SDK
- Firebase Messaging
- Firebase Analytics
- Crashlytics 또는 Sentry

필수 Android 권한:

- INTERNET
- ACCESS_FINE_LOCATION 또는 ACCESS_COARSE_LOCATION
- POST_NOTIFICATIONS
- READ_MEDIA_IMAGES
- CAMERA는 앱 내 촬영을 지원할 경우에만 요청

권한 원칙:

- 위치 권한은 추천에 필수로 강제하지 않는다.
- 현재 위치 기반 추천을 누를 때 요청한다.
- 사진 권한은 업로드 시점에 요청한다.
- 알림 권한은 첫 실행이 아니라 저장/댓글/인기 코스 흐름에서 자연스럽게 요청한다.

### 9.2 백엔드

권장:

- FastAPI
- PostgreSQL
- SQLAlchemy 또는 SQLModel
- Alembic
- Redis 캐시
- Background worker
- Sentry

백엔드 책임:

- AI 호출
- 장소 검색
- 경로 계산
- 코스 검증
- DB 저장
- 인증 검증
- 이미지 업로드 권한 발급
- 신고 처리
- 알림 발송
- 비용 제한

### 9.3 DB

권장:

- PostgreSQL
- 위치 검색이 중요해지면 PostGIS

인덱스:

- courses.region
- courses.visibility
- courses.created_at
- courses.like_count
- places.latitude/longitude
- bookmarks.user_id
- likes.target_type/target_id
- comments.course_id
- reports.status

### 9.4 관리자 도구

Android 앱과 별도로 웹 관리자 페이지가 필요하다.

기능:

- 신고 목록
- 게시물 숨김
- 댓글 숨김
- 사용자 제한
- 인기 코스 확인
- 외부 API 실패 로그 확인
- AI 추천 실패 로그 확인
- 업로드 이미지 검토

## 10. 운영 지표

### 10.1 핵심 지표

- 추천 생성 수
- 추천 성공률
- 코스 상세 진입률
- 저장률
- 공유율
- 공개 전환율
- 사진 업로드율
- 피드 좋아요율
- 피드 저장률
- 이 코스 따라가기 클릭률
- 1일 재방문율
- 7일 재방문율

### 10.2 품질 지표

- 외부 API 실패율
- AI 추천 실패율
- 좌표 누락률
- 경로 계산 실패율
- 예산 초과 추천 비율
- 신고 발생률
- 이미지 업로드 실패율
- 앱 크래시율

### 10.3 비용 지표

- AI 호출 수
- AI 호출당 평균 비용
- 지도/경로 API 호출 수
- 이미지 저장 용량
- 이미지 트래픽
- 푸시 발송 수

## 11. 출시 전 필수 준비

### 11.1 제품

- 서비스명 전체 교체: `Smart Date Planner` -> `오늘!뭐해?`
- 데이트 중심 문구 정리
- Android 모바일 UI 우선 재설계
- 추천 조건 단순화
- 결과 화면 3개 코스 비교
- 지도 캐릭터 마커 시스템 적용
- 코스 상세 정리
- 피드 화면 추가
- 사진 업로드 추가
- 짧은 후기/댓글 추가
- 좋아요/저장/따라가기 추가
- 신고/숨김/차단 추가

### 11.2 기술

- 현재 프로젝트 빌드 문제 해결
- 프론트/백엔드 경로 오류 수정
- OpenAI/Gemini 중 하나로 통일
- 지도 제공사 결정
- 장소 검색 제공사 결정
- 경로 API 결정
- DB 도입
- 로그인 도입
- 이미지 저장소 도입
- API 키 서버 보관
- 환경변수 문서화
- CI/CD 구성
- Android 릴리즈 빌드 구성
- Google Play 내부 테스트 트랙 준비

### 11.3 운영

- 개인정보처리방침
- 이용약관
- UGC 정책
- 신고 처리 정책
- 계정 삭제 정책
- 데이터 삭제 요청 처리
- 관리자 페이지
- 고객 문의 메일
- 에러 모니터링
- API 비용 제한
- 로그 수집
- 정식 출시 전 QA/피드백 폼

## 12. 우선순위 로드맵

### Phase 0. 현재 프로젝트 정리

- 실행 불가 요소 복구
- README와 실제 코드 불일치 수정
- API 의존성 정리
- 지도 라우팅 오류 수정
- 서비스명 교체
- 데이트 중심 플로우로 정리

### Phase 1. Android 1차 완성본 기반

- Android 앱 프로젝트 구성
- 홈/추천 입력/추천 결과/코스 상세 구현
- 지도 SDK 적용
- 캐릭터 마커 기본 적용
- 백엔드 추천 API 구현
- 장소 검색/경로 계산 연동
- 저장/공유 기본 구현

### Phase 2. 계정과 커뮤니티

- 로그인
- DB 저장
- 공개 코스 피드
- 좋아요
- 북마크
- 이 코스 따라가기
- 프로필

### Phase 3. 사진과 후기

- 사진 업로드
- 대표 사진
- 짧은 후기/댓글
- 반응 버튼
- 신고
- 숨김
- 차단
- 관리자 검토

### Phase 4. 출시 준비

- Google Play 내부 테스트
- 개인정보처리방침/이용약관
- Data safety 작성
- UGC 정책 대응
- Crash/Analytics 연결
- 정식 출시 전 QA 사용자 모집
- API 비용 모니터링

### Phase 5. 성장 기능

- 날씨 기반 추천
- 문화/전시 API 강화
- 알림 추천
- 지역별 인기 코스
- 기념일 코스
- 친구/혼자/가족 확장
- 광고 또는 제휴 모델 검토

## 13. 최종 방향 요약

`오늘!뭐해?`는 단순 AI 추천 앱으로 만들면 약하다. 사업화하려면 `AI 데이트 코스 추천 + 캐릭터 지도 + 사진 기반 코스 피드 + 좋아요/댓글/저장 + 이 코스 따라가기`를 하나의 루프로 묶어야 한다.

초기 출시는 Android 앱 우선이 맞다. 다만 Android 앱 안에 모든 운영 기능을 넣지 말고, 관리자와 공유 랜딩은 웹으로 분리한다. 사진과 댓글을 처음부터 포함하되, 신고/차단/운영 정책을 같이 넣어야 Google Play 출시와 실제 운영이 가능하다.

가장 먼저 해야 할 일은 현재 프로젝트를 실행 가능한 상태로 복구하고, 브랜드와 구조를 `오늘!뭐해?` 기준으로 갈아엎는 것이다. 그 다음 Android 앱, 지도 캐릭터, 커뮤니티 피드, 사진/후기 순서로 확장한다.
