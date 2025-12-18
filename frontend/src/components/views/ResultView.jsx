import React from 'react';
import {
    MapPin,
    Heart,
    Clock,
    Navigation,
    Share2,
    RefreshCw,
    Star,
    List,
    Map as MapIcon,
    Wallet,
    Users,
    Bookmark,
    AlertCircle
} from 'lucide-react';
import KakaoMap from '../map/KakaoMap';
import MapErrorBoundary from '../map/MapErrorBoundary';
import NearbyEvents from '../culture/NearbyEvents';
import { saveCourse } from '../../utils/storage';
import { calculateTotalCost, formatCost, isBudgetExceeded } from '../../utils/cost';

const ResultView = ({
    result,
    formData,
    resetPlanner,
    viewMode,
    setViewMode,
    selectedPlaceId,
    setSelectedPlaceId,
    nearbyEvents,
    onAddEventToCourse
}) => (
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

export default ResultView;
