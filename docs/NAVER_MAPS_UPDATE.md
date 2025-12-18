# Naver Maps API v3 업데이트 안내

## 🚨 중요 변경사항

네이버 지도 API가 새 버전으로 업데이트되었습니다.

### 변경 내용

#### 1. URL 변경
- **변경 전:** `https://openapi.map.naver.com/openapi/v3/maps.js`
- **변경 후:** `https://oapi.map.naver.com/openapi/v3/maps.js`

#### 2. 파라미터 이름 변경
- **변경 전:** `ncpClientId=YOUR_CLIENT_ID`
- **변경 후:** `ncpKeyId=YOUR_CLIENT_ID`

### 적용된 파일

1. ✅ [index.html](file:///home/lkk/SDP/index.html)
2. ✅ [test_map.html](file:///home/lkk/SDP/test_map.html)

### 새로운 스크립트 형식

```html
<script type="text/javascript" src="https://oapi.map.naver.com/openapi/v3/maps.js?ncpKeyId=YOUR_CLIENT_ID"></script>
```

### 참고 문서

- [공식 공지사항](https://www.ncloud.com/support/notice/all/1930)
- [변경 적용 가이드](https://navermaps.github.io/maps.js.ncp/docs/tutorial-2-Getting-Started.html)

### 인증 실패 처리

인증 실패를 감지하려면 전역 함수를 추가할 수 있습니다:

```javascript
window.navermap_authFailure = function () {
    console.error('Naver Maps API 인증 실패');
    // 에러 처리 로직
};
```

---

**업데이트 완료!** 이제 새로운 API 형식으로 지도가 정상 작동합니다.
