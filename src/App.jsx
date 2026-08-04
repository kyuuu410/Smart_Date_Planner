import React, { useState, useEffect } from 'react';
import {
    MapPin,
    Heart,
    Coffee,
    Utensils,
    Gamepad2,
    Navigation,
    Clock,
    Sparkles,
    ChevronRight,
    Share2,
    RefreshCw,
    Star,
    List,
    Map as MapIcon,
    X,
    ChefHat,
    Ban,
    Wallet,
    Users,
    ExternalLink,
    Bookmark,
    BookmarkCheck,
    Trash2,
    AlertCircle,
    Calendar
} from 'lucide-react';
import { generateDateCourse, getNearbyCultureEvents, getDirections } from './services/api';
import KakaoMap from './components/map/KakaoMap';
import MapErrorBoundary from './components/map/MapErrorBoundary';
import CultureCarousel from './components/culture/CultureCarousel';
import NearbyEvents from './components/culture/NearbyEvents';
import { saveCourse, getSavedCourses, deleteCourse } from './utils/storage';
import { calculateTotalCost, formatCost, isBudgetExceeded } from './utils/cost';




const ActivityIcon = ({ type, className }) => {
    switch (type) {
        case 'restaurant': return <Utensils className={className} />;
        case 'cafe': return <Coffee className={className} />;
        case 'activity': return <Gamepad2 className={className} />;
        default: return <MapPin className={className} />;
    }
};

const InputView = ({ formData, setFormData, handleSubmit }) => (
    <div className="w-full h-full overflow-y-auto px-4 py-10">
        <div className="flex flex-col items-center justify-start min-h-full">
            <div className="text-center mb-8">
                <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-tr from-rose-100 to-rose-50 rounded-full mb-4 shadow-sm">
                    <Heart className="w-10 h-10 text-rose-500" fill="currentColor" />
                </div>
                <h1 className="text-3xl font-bold text-gray-800 mb-2">오늘!뭐해?</h1>
                <p className="text-gray-500">오늘 데이트 뭐하지? 코스부터 동선까지 바로 정해드려요</p>
            </div>

            <div className="w-full max-w-lg bg-white rounded-3xl shadow-xl border border-rose-100 relative overflow-hidden mb-10">
                <div className="absolute top-0 left-0 w-full h-2 bg-gradient-to-r from-rose-400 to-pink-500"></div>
                <form onSubmit={handleSubmit} className="p-8 space-y-8 relative z-10">

                    {/* Section 1: Basic Info */}
                    <div className="space-y-4">
                        <h3 className="text-sm font-bold text-rose-500 uppercase tracking-wide flex items-center gap-2">
                            <MapPin className="w-4 h-4" /> 기본 설정
                        </h3>

                        <div>
                            <label className="block text-sm font-bold text-gray-700 mb-2">어디로 가시나요?</label>
                            <input
                                type="text"
                                value={formData.location}
                                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                                placeholder="예: 성수동, 연남동"
                                className="w-full px-4 py-3 bg-gray-50 border-2 border-transparent focus:bg-white focus:border-rose-500 rounded-xl focus:outline-none transition-all font-medium"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-bold text-gray-700 mb-2">누구와 함께하나요?</label>
                            <div className="flex bg-gray-100 rounded-xl p-1">
                                {['연인', '친구', '썸'].map(p => (
                                    <button
                                        key={p}
                                        type="button"
                                        onClick={() => setFormData({ ...formData, partner: p })}
                                        className={`flex-1 py-2 text-sm font-bold rounded-lg transition-all ${formData.partner === p ? 'bg-white text-rose-600 shadow-sm' : 'text-gray-500 hover:text-gray-700'
                                            }`}
                                    >
                                        {p}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>

                    <hr className="border-gray-100" />

                    {/* Section 2: Detailed Preferences */}
                    <div className="space-y-5">
                        <h3 className="text-sm font-bold text-rose-500 uppercase tracking-wide flex items-center gap-2">
                            <ChefHat className="w-4 h-4" /> 취향 설정
                        </h3>

                        <div>
                            <label className="block text-sm font-bold text-gray-700 mb-2">선호하는 메뉴</label>
                            <div className="grid grid-cols-4 gap-2">
                                {['양식', '한식', '일식', '중식'].map((cat) => (
                                    <button
                                        key={cat}
                                        type="button"
                                        onClick={() => setFormData({ ...formData, foodCategory: cat })}
                                        className={`py-2 px-2 rounded-xl text-xs font-bold transition-all border ${formData.foodCategory === cat
                                            ? 'border-rose-500 bg-rose-50 text-rose-600'
                                            : 'border-gray-200 bg-white text-gray-500 hover:bg-gray-50'
                                            }`}
                                    >
                                        {cat}
                                    </button>
                                ))}
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                                <Gamepad2 className="w-4 h-4 text-rose-500" /> 데이트 활동
                            </label>
                            <select
                                value={formData.activity || '영화'}
                                onChange={(e) => setFormData({ ...formData, activity: e.target.value })}
                                className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors bg-white"
                            >
                                <option value="영화">영화 보기 🎬</option>
                                <option value="전시회">전시회/갤러리 🎨</option>
                                <option value="공원산책">공원 산책 🌳</option>
                                <option value="쇼핑">쇼핑 🛍️</option>
                                <option value="노래방">노래방 🎤</option>
                                <option value="방탈출">방탈출 카페 🔐</option>
                                <option value="보드게임">보드게임 카페 🎲</option>
                                <option value="놀이공원">놀이공원 🎡</option>
                            </select>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                                    <Utensils className="w-3 h-3 text-rose-400" /> 식사 예산 (2인)
                                </label>
                                <div className="relative">
                                    <input
                                        type="number"
                                        value={formData.restaurantBudget}
                                        onChange={(e) => setFormData({ ...formData, restaurantBudget: e.target.value })}
                                        placeholder="예: 50000"
                                        step="10000"
                                        min="20000"
                                        className="w-full px-3 py-2 bg-gray-50 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-rose-500 pr-12"
                                    />
                                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm">원</span>
                                </div>
                            </div>
                            <div>
                                <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                                    <Coffee className="w-3 h-3 text-amber-500" /> 카페 예산 (2인)
                                </label>
                                <div className="relative">
                                    <input
                                        type="number"
                                        value={formData.cafeBudget}
                                        onChange={(e) => setFormData({ ...formData, cafeBudget: e.target.value })}
                                        placeholder="예: 20000"
                                        step="5000"
                                        min="10000"
                                        className="w-full px-3 py-2 bg-gray-50 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-rose-500 pr-12"
                                    />
                                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm">원</span>
                                </div>
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                                <Ban className="w-3 h-3 text-gray-400" /> 못 먹는 음식
                            </label>
                            <input
                                type="text"
                                value={formData.dislikedFood}
                                onChange={(e) => setFormData({ ...formData, dislikedFood: e.target.value })}
                                placeholder="예: 오이, 고수"
                                className="w-full px-3 py-2 bg-gray-50 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-rose-500"
                            />
                        </div>
                    </div>

                    {/* Date Picker */}
                    <div>
                        <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                            <Calendar className="w-4 h-4 text-rose-500" /> 데이트 날짜
                        </label>
                        <input
                            type="date"
                            value={formData.date || ''}
                            onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                            min={new Date().toISOString().split('T')[0]}
                            className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-rose-400 focus:outline-none transition-colors bg-white"
                        />
                        <p className="text-xs text-gray-400 mt-1">선택하면 해당 날짜의 문화행사를 추천해드려요</p>
                    </div>

                    <div>
                        <label className="block text-sm font-bold text-gray-700 mb-2 flex items-center gap-1">
                            🚗 이동수단
                        </label>
                        <div className="grid grid-cols-3 gap-2">
                            {[
                                { value: '도보', icon: '🚶', desc: '500m 이내' },
                                { value: '차량', icon: '🚗', desc: '5km 이내' },
                                { value: '대중교통', icon: '🚇', desc: '제한없음' }
                            ].map((mode) => (
                                <button
                                    key={mode.value}
                                    type="button"
                                    onClick={() => setFormData({ ...formData, transportMode: mode.value })}
                                    className={`py-3 px-2 rounded-xl text-xs font-bold transition-all border flex flex-col items-center gap-1 ${formData.transportMode === mode.value
                                        ? 'border-rose-500 bg-rose-50 text-rose-600'
                                        : 'border-gray-200 bg-white text-gray-500 hover:bg-gray-50'
                                        }`}
                                >
                                    <span className="text-2xl">{mode.icon}</span>
                                    <span>{mode.value}</span>
                                    <span className="text-[10px] text-gray-400">{mode.desc}</span>
                                </button>
                            ))}
                        </div>
                    </div>

                    <button
                        type="submit"
                        className="w-full bg-gradient-to-r from-rose-500 to-pink-600 text-white py-4 rounded-2xl font-bold text-lg shadow-lg hover:shadow-xl hover:scale-[1.02] active:scale-[0.98] transition-all flex items-center justify-center gap-2 mt-4"
                    >
                        <Sparkles className="w-5 h-5" />
                        맞춤 코스 생성하기
                    </button>
                </form>
            </div>

            {/* Culture Carousel */}
            <div className="w-full max-w-lg">
                <CultureCarousel
                    sido={formData.location?.includes('부산') ? '부산' : '서울'}
                    onEventClick={(event) => {
                        alert(`🎭 ${event.title}\n📍 ${event.place}\n📅 ${event.startDate} ~ ${event.endDate}`);
                    }}
                />
            </div>
        </div>
    </div>
);

const LoadingView = ({ formData }) => (
    <div className="flex flex-col items-center justify-center min-h-[80vh] px-4 text-center">
        <div className="relative w-32 h-32 mb-8">
            <svg className="animate-spin w-full h-full text-rose-200" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <ChefHat className="absolute inset-0 m-auto w-10 h-10 text-rose-500 animate-bounce" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 mb-3">AI 셰프가 코스를 요리 중...</h2>
        <p className="text-gray-500 mb-2">
            {formData.location}의 {formData.foodCategory} 맛집을 찾고 있습니다.
        </p>
        {formData.dislikedFood && (
            <p className="text-rose-500 text-sm font-medium bg-rose-50 px-3 py-1 rounded-full inline-block">
                ⚠️ '{formData.dislikedFood}' 제외 옵션 적용 중
            </p>
        )}
    </div>
);

const ResultView = ({ result, formData, resetPlanner, viewMode, setViewMode, selectedPlaceId, setSelectedPlaceId, nearbyEvents, onAddEventToCourse }) => (
    <div className="max-w-md mx-auto px-4 pb-20 animate-fadeIn h-screen flex flex-col">
        {/* Top Bar */}
        <div className="pt-6 pb-4 flex items-center justify-between bg-gray-50 shrink-0">
            <button onClick={resetPlanner} className="text-gray-500 hover:text-gray-800 font-medium text-sm flex items-center gap-1">
                <RefreshCw className="w-3 h-3" /> 처음으로
            </button>
            <div className="flex bg-white rounded-full p-1 shadow-sm border border-gray-200">
                <button
                    onClick={() => setViewMode('list')}
                    className={`px-4 py-1.5 rounded-full text-xs font-bold flex items-center gap-1.5 transition-all ${viewMode === 'list' ? 'bg-gray-900 text-white' : 'text-gray-500 hover:bg-gray-100'
                        }`}
                >
                    <List className="w-3 h-3" /> 목록
                </button>
                <button
                    onClick={() => setViewMode('map')}
                    className={`px-4 py-1.5 rounded-full text-xs font-bold flex items-center gap-1.5 transition-all ${viewMode === 'map' ? 'bg-gray-900 text-white' : 'text-gray-500 hover:bg-gray-100'
                        }`}
                >
                    <MapIcon className="w-3 h-3" /> 지도
                </button>
            </div>
        </div>

        <div className="flex-1 overflow-y-auto pb-20 no-scrollbar">
            {/* Summary */}
            <div className="mb-6 bg-white/80 backdrop-blur-lg p-5 rounded-3xl shadow-lg border border-rose-100">
                <div className="flex items-start justify-between mb-2">
                    <h1 className="text-xl font-bold text-gray-900 leading-tight">{result.title}</h1>
                    <div className="bg-rose-100 text-rose-600 p-2 rounded-full">
                        {formData.partner === '연인' ? <Heart className="w-4 h-4 fill-current" /> : <Users className="w-4 h-4" />}
                    </div>
                </div>
                <p className="text-sm text-gray-600 mb-4 leading-relaxed">
                    {result.description}
                </p>
                <div className="flex items-center gap-4 text-xs font-medium text-gray-500 bg-gray-50 p-3 rounded-xl mb-3">
                    <span className="flex items-center gap-1"><Clock className="w-3 h-3 text-rose-400" /> {result.totalTime}</span>
                    <span className="w-px h-3 bg-gray-300"></span>
                    <span className="flex items-center gap-1"><Navigation className="w-3 h-3 text-rose-400" /> {result.totalDistance}</span>
                    {result.routeSummary && result.routeSummary.taxiFare > 0 && (
                        <>
                            <span className="w-px h-3 bg-gray-300"></span>
                            <span className="flex items-center gap-1"><Wallet className="w-3 h-3 text-rose-400" /> 택시 {(result.routeSummary.taxiFare / 1000).toFixed(0)}천원</span>
                        </>
                    )}
                </div>

                {/* Cost Breakdown */}
                {(() => {
                    const costData = calculateTotalCost(result.steps, result.routeSegments, formData, formData.location);
                    const isOverBudget = isBudgetExceeded(costData);

                    // Count how many prices are from blogs
                    const blogPriceCount = result.steps.filter(s => s.estimatedPrice && s.estimatedPrice > 0).length;
                    const totalPlaces = result.steps.filter(s => s.type !== 'move').length;

                    return (
                        <div className="bg-gradient-to-br from-rose-50 to-pink-50 p-4 rounded-xl mb-3">
                            <div className="flex items-center justify-between mb-2">
                                <h3 className="font-bold text-sm text-gray-800">💰 예상 비용</h3>
                                <div className="flex items-center gap-2">
                                    {blogPriceCount > 0 && (
                                        <span className="text-[10px] bg-green-100 text-green-700 px-2 py-0.5 rounded-full font-semibold">
                                            실제 가격 {blogPriceCount}/{totalPlaces}
                                        </span>
                                    )}
                                    {isOverBudget && (
                                        <span className="text-xs text-orange-600 flex items-center gap-1">
                                            <AlertCircle className="w-3 h-3" />
                                            예산 초과
                                        </span>
                                    )}
                                </div>
                            </div>
                            <div className="space-y-1 text-xs">
                                {costData.breakdown.food > 0 && (
                                    <div className="flex justify-between text-gray-600">
                                        <span>식사</span>
                                        <span className="font-semibold">{formatCost(costData.breakdown.food)}</span>
                                    </div>
                                )}
                                {costData.breakdown.cafe > 0 && (
                                    <div className="flex justify-between text-gray-600">
                                        <span>카페</span>
                                        <span className="font-semibold">{formatCost(costData.breakdown.cafe)}</span>
                                    </div>
                                )}
                                {costData.breakdown.transport > 0 && (
                                    <div className="flex justify-between text-gray-600">
                                        <span>교통비</span>
                                        <span className="font-semibold">{formatCost(costData.breakdown.transport)}</span>
                                    </div>
                                )}
                                {costData.breakdown.activity > 0 && (
                                    <div className="flex justify-between text-gray-600">
                                        <span>활동</span>
                                        <span className="font-semibold">{formatCost(costData.breakdown.activity)}</span>
                                    </div>
                                )}
                                <hr className="border-rose-200 my-2" />
                                <div className="flex justify-between font-bold text-rose-600">
                                    <span>총 예상 비용</span>
                                    <span className="text-base">{formatCost(costData.total)}</span>
                                </div>
                            </div>
                        </div>
                    );
                })()}

                {/* Save Button */}
                <button
                    onClick={() => {
                        const saved = saveCourse(result);
                        if (saved) {
                            alert('✅ 코스가 저장되었습니다!');
                        }
                    }}
                    className="w-full bg-gradient-to-r from-rose-500 to-pink-600 text-white py-3 rounded-xl font-bold text-sm shadow-md hover:shadow-lg transition-all flex items-center justify-center gap-2"
                >
                    <Bookmark className="w-4 h-4" />
                    이 코스 저장하기
                </button>
            </div>

            {/* Nearby Cultural Events */}
            {nearbyEvents && nearbyEvents.length > 0 && (
                <NearbyEvents
                    events={nearbyEvents}
                    onAddToCourse={onAddEventToCourse}
                />
            )}

            {viewMode === 'map' ? (
                <div className="w-full h-[60vh] rounded-3xl overflow-hidden shadow-inner border border-gray-200 relative">
                    <MapErrorBoundary>
                        <KakaoMap
                            places={result.steps.filter(s => s.type !== 'move')}
                            routeSegments={result.routeSegments}
                            selectedPlaceId={selectedPlaceId}
                            onSelectPlace={setSelectedPlaceId}
                        />
                    </MapErrorBoundary>
                </div>
            ) : (
                /* List View */
                <div className="space-y-0 relative px-1">
                    <div className="absolute left-[1.65rem] top-4 bottom-4 w-0.5 bg-gray-100"></div>
                    {result.steps.map((step, index) => {
                        if (step.type === 'move') {
                            return (
                                <div key={step.id} className="relative pl-16 py-3 pr-2">
                                    <div className="absolute left-[1.15rem] top-1/2 -translate-y-1/2 w-8 h-8 bg-white border border-gray-100 rounded-full flex items-center justify-center z-10 shadow-sm">
                                        <span className="text-[10px] text-gray-400 font-bold">{step.duration}</span>
                                    </div>
                                </div>
                            );
                        }
                        return (
                            <div key={step.id} className="relative pl-16 py-2">
                                {/* Marker */}
                                <div className="absolute left-3 top-6 w-8 h-8 bg-white border-2 border-rose-500 rounded-full flex items-center justify-center z-10 shadow-sm">
                                    <span className="text-xs font-bold text-rose-500">{Math.ceil((index + 1) / 2)}</span>
                                </div>

                                {/* Card */}
                                <div
                                    className="bg-white/80 backdrop-blur-sm rounded-2xl p-5 shadow-md border border-gray-100 hover:border-rose-200 hover:shadow-lg transition-all cursor-pointer group"
                                    onClick={() => setSelectedPlaceId(step.id)}
                                >
                                    <div className="flex justify-between items-start mb-2">
                                        <span className="text-[10px] font-bold text-rose-600 bg-rose-50 px-2 py-1 rounded-full group-hover:bg-rose-100 transition-colors">
                                            {step.category}
                                        </span>
                                        <div className="flex items-center gap-1 text-xs font-bold text-gray-800">
                                            <Star className="w-3 h-3 text-yellow-400 fill-current" /> {step.rating}
                                        </div>
                                    </div>
                                    <h3 className="font-bold text-gray-900 text-lg mb-1 group-hover:text-rose-600 transition-colors">{step.name}</h3>
                                    <p className="text-sm text-gray-500 mb-3 line-clamp-2">{step.description}</p>

                                    {/* Cultural Event Information */}
                                    {step.is_cultural_event && step.event_title && (
                                        <div className="mb-3 p-3 bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg border border-purple-100">
                                            <div className="flex items-start gap-2">
                                                <span className="text-purple-600 text-lg">🎭</span>
                                                <div className="flex-1">
                                                    <div className="text-sm font-bold text-purple-900 mb-1">
                                                        {step.event_title}
                                                    </div>
                                                    <div className="text-xs text-purple-600 flex items-center gap-1">
                                                        <Clock className="w-3 h-3" />
                                                        {step.event_dates}
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    )}

                                    <div className="flex items-center gap-2 text-xs text-gray-400">
                                        <MapPin className="w-3 h-3" /> {step.location}
                                    </div>

                                    {/* Deep Links */}
                                    <div className="flex gap-2 mt-3 pt-3 border-t border-gray-50">
                                        <a
                                            href={`https://map.naver.com/v5/search/${encodeURIComponent(step.name)}`}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="flex-1 py-2 bg-[#03C75A] text-white text-xs font-bold rounded-lg flex items-center justify-center gap-1 hover:opacity-90 transition-opacity"
                                            onClick={(e) => e.stopPropagation()}
                                        >
                                            N 네이버 지도
                                        </a>
                                        <a
                                            href={`https://map.kakao.com/link/search/${encodeURIComponent(step.name)}`}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="flex-1 py-2 bg-[#FEE500] text-[#191919] text-xs font-bold rounded-lg flex items-center justify-center gap-1 hover:opacity-90 transition-opacity"
                                            onClick={(e) => e.stopPropagation()}
                                        >
                                            K 카카오맵
                                        </a>
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>

        {/* Floating Action Button */}
        <div className="fixed bottom-6 left-0 right-0 px-8 flex justify-center pointer-events-none">
            <button
                onClick={() => alert("공유하기 기능은 준비중입니다!")}
                className="bg-gray-900 text-white px-6 py-3 rounded-full shadow-lg font-bold text-sm pointer-events-auto flex items-center gap-2 hover:bg-gray-800 transition-colors transform hover:-translate-y-1"
            >
                <Share2 className="w-4 h-4" /> 친구에게 코스 공유
            </button>
        </div>
    </div>
);

const SmartDatePlanner = () => {
    console.log('🚀 [App.jsx] SmartDatePlanner Rendering');
    const [step, setStep] = useState('input');
    const [formData, setFormData] = useState({
        location: '',
        vibe: '로맨틱한',
        foodCategory: '양식',
        dislikedFood: '',
        restaurantBudget: 50000,
        cafeBudget: 20000,
        partner: '연인',
        transportMode: '도보',
        date: ''
    });
    const [result, setResult] = useState(null);
    const [nearbyEvents, setNearbyEvents] = useState([]);
    const [viewMode, setViewMode] = useState('list');
    const [selectedPlaceId, setSelectedPlaceId] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!formData.location) return alert("지역을 입력해주세요!");
        setStep('loading');
        try {
            const plan = await generateDateCourse(formData);
            setResult(plan);
            setStep('result');
            setViewMode('list');

            // Fetch nearby cultural events
            const places = plan.steps?.filter(s => s.type !== 'move' && s.lat && s.lng);
            if (places && places.length > 0) {
                const centerPlace = places[Math.floor(places.length / 2)];
                try {
                    const eventsData = await getNearbyCultureEvents(centerPlace.lat, centerPlace.lng, 3);
                    setNearbyEvents(eventsData.events || []);
                    console.log('🎭 Fetched nearby events:', eventsData.events?.length);
                } catch (err) {
                    console.log('⚠️ Could not fetch nearby events:', err);
                    setNearbyEvents([]);
                }
            }
        } catch (error) {
            console.error(error);
            alert("코스 생성 중 오류가 발생했습니다. API 키를 확인해주세요.");
            setStep('input');
        }
    };

    const resetPlanner = () => {
        setStep('input');
        setResult(null);
        setNearbyEvents([]);
        setFormData({
            location: '',
            vibe: '로맨틱한',
            foodCategory: '양식',
            dislikedFood: '',
            restaurantBudget: 50000,
            cafeBudget: 20000,
            partner: '연인',
            transportMode: '도보',
            date: ''
        });
        setSelectedPlaceId(null);
    };

    return (
        <>
            {/* Gradient Background */}
            <div className="fixed inset-0 -z-10 bg-gradient-to-br from-rose-50 via-pink-50 to-purple-50"></div>

            <div className="h-screen bg-transparent md:bg-transparent font-sans selection:bg-rose-200 overflow-auto flex flex-col relative">
                <style>{`
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
        @keyframes dash {
          to { stroke-dashoffset: -24; }
        }
        .animate-dash {
          animation: dash 2s linear infinite;
        }
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out forwards;
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>

                {step === 'input' && (
                    <InputView
                        formData={formData}
                        setFormData={setFormData}
                        handleSubmit={handleSubmit}
                    />
                )}
                {step === 'loading' && <LoadingView formData={formData} />}
                {step === 'result' && result && (
                    <ResultView
                        result={result}
                        formData={formData}
                        resetPlanner={resetPlanner}
                        viewMode={viewMode}
                        setViewMode={setViewMode}
                        selectedPlaceId={selectedPlaceId}
                        setSelectedPlaceId={setSelectedPlaceId}
                        nearbyEvents={nearbyEvents}
                        onAddEventToCourse={async (event) => {
                            // 1. Find last place to calculate route from
                            const places = result.steps.filter(s => s.type !== 'move');
                            const lastPlace = places[places.length - 1];

                            // 2. Create new step from event
                            const maxId = Math.max(...result.steps.map(s => s.id), 0);
                            const newStepId = maxId + 1;
                            const moveStepId = maxId + 2;

                            const newStep = {
                                id: newStepId,
                                type: 'activity',
                                name: event.place || event.title,
                                description: event.title,
                                category: event.realmName || '문화행사',
                                location: event.place,
                                time: '60분',
                                rating: 4.5,
                                lat: event.gpsY ? parseFloat(event.gpsY) : null,
                                lng: event.gpsX ? parseFloat(event.gpsX) : null,
                                estimatedPrice: 0,
                                is_cultural_event: true,
                                event_title: event.title,
                                event_dates: `${event.startDate} ~ ${event.endDate}`
                            };

                            let moveStep = null;
                            let newRouteSegment = null;

                            // 3. Calculate route if possible
                            if (lastPlace && lastPlace.lat && lastPlace.lng && newStep.lat && newStep.lng) {
                                try {
                                    const routeData = await getDirections(
                                        lastPlace.lng, lastPlace.lat,
                                        newStep.lng, newStep.lat,
                                        formData.transportMode || '도보'
                                    );

                                    if (routeData) {
                                        moveStep = {
                                            id: moveStepId,
                                            type: 'move',
                                            mode: routeData.mode,
                                            duration: `${Math.round(routeData.duration / 60)}분`,
                                            distance: `${(routeData.distance / 1000).toFixed(1)}km`,
                                            startId: lastPlace.id,
                                            endId: newStepId
                                        };

                                        newRouteSegment = {
                                            path: routeData.path,
                                            distance: routeData.distance,
                                            duration: routeData.duration,
                                            mode: routeData.mode,
                                            segmentIndex: result.routeSegments ? result.routeSegments.length : 0
                                        };
                                    }
                                } catch (err) {
                                    console.error("Failed to calculate route:", err);
                                }
                            }

                            // 4. Update state
                            const updatedSteps = [...result.steps];
                            if (moveStep) updatedSteps.push(moveStep);
                            updatedSteps.push(newStep);

                            const updatedSegments = result.routeSegments ? [...result.routeSegments] : [];
                            if (newRouteSegment) updatedSegments.push(newRouteSegment);

                            setResult({
                                ...result,
                                steps: updatedSteps,
                                routeSegments: updatedSegments
                            });

                            // Remove from nearby events
                            setNearbyEvents(nearbyEvents.filter(e => e.seq !== event.seq));

                            alert(`✅ "${event.title}" 이벤트가 코스에 추가되었습니다!`);
                        }}
                    />
                )}
            </div>
        </>
    );
};

export default SmartDatePlanner;
