import React from 'react';
import {
    MapPin,
    Heart,
    Coffee,
    Utensils,
    Gamepad2,
    Sparkles,
    ChefHat,
    Ban,
    Calendar
} from 'lucide-react';
import CultureCarousel from '../culture/CultureCarousel';

const InputView = ({ formData, setFormData, handleSubmit }) => (
    <div className="w-full h-full overflow-y-auto px-4 py-10">
        <div className="flex flex-col items-center justify-start min-h-full">
            <div className="text-center mb-8">
                <div className="inline-flex items-center justify-center w-20 h-20 bg-gradient-to-tr from-rose-100 to-rose-50 rounded-full mb-4 shadow-sm">
                    <Heart className="w-10 h-10 text-rose-500" fill="currentColor" />
                </div>
                <h1 className="text-3xl font-bold text-gray-800 mb-2">Smart Date Planner</h1>
                <p className="text-gray-500">취향까지 저격하는 완벽한 데이트 코스</p>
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

export default InputView;
