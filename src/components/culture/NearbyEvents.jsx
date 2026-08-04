import React from 'react';
import { Calendar, MapPin, Navigation, Plus, ExternalLink } from 'lucide-react';

const NearbyEvents = ({ events, onAddToCourse }) => {
    if (!events || events.length === 0) {
        return null;
    }

    const formatDate = (dateStr) => {
        if (!dateStr || dateStr.length !== 8) return dateStr;
        return `${dateStr.slice(0, 4)}.${dateStr.slice(4, 6)}.${dateStr.slice(6, 8)}`;
    };

    const getRealmEmoji = (realm) => {
        const emojis = {
            '전시': '🎨',
            '연극': '🎭',
            '음악': '🎵',
            '콘서트': '🎵',
            '뮤지컬': '🎼',
            '무용': '💃',
            '축제': '🎉',
            '교육': '📚',
        };
        return emojis[realm] || '🎭';
    };

    return (
        <div className="mb-6 bg-gradient-to-br from-purple-50 to-pink-50 p-5 rounded-3xl border border-purple-100">
            {/* Header */}
            <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 bg-purple-500 rounded-full flex items-center justify-center">
                    <span className="text-white text-sm">🎭</span>
                </div>
                <div>
                    <h3 className="font-bold text-gray-900">근처에서 이런 행사도 열려요!</h3>
                    <p className="text-xs text-gray-500">코스 근처에서 진행 중인 문화 행사</p>
                </div>
            </div>

            {/* Events Grid */}
            <div className="space-y-3">
                {events.map((event, index) => (
                    <div
                        key={event.seq || index}
                        className="bg-white rounded-2xl p-4 shadow-sm hover:shadow-md transition-all border border-purple-50"
                    >
                        <div className="flex gap-3">
                            {/* Thumbnail or Emoji */}
                            <div className="w-16 h-16 flex-shrink-0 bg-gradient-to-br from-purple-100 to-pink-100 
                                            rounded-xl flex items-center justify-center overflow-hidden">
                                {event.thumbnail ? (
                                    <img
                                        src={event.thumbnail}
                                        alt={event.title}
                                        className="w-full h-full object-cover"
                                        onError={(e) => { e.target.style.display = 'none'; }}
                                    />
                                ) : (
                                    <span className="text-2xl">{getRealmEmoji(event.realmName)}</span>
                                )}
                            </div>

                            {/* Content */}
                            <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2 mb-1">
                                    <span className="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full font-bold">
                                        {event.realmName}
                                    </span>
                                    {event.distance && (
                                        <span className="text-xs text-gray-400 flex items-center gap-1">
                                            <Navigation className="w-3 h-3" />
                                            {event.distance}km
                                        </span>
                                    )}
                                </div>
                                <h4 className="font-bold text-sm text-gray-900 line-clamp-1">
                                    {event.title}
                                </h4>
                                <div className="flex items-center gap-1 mt-1 text-xs text-gray-500">
                                    <MapPin className="w-3 h-3" />
                                    <span className="line-clamp-1">{event.place}</span>
                                </div>
                                <div className="flex items-center gap-1 mt-1 text-xs text-purple-600">
                                    <Calendar className="w-3 h-3" />
                                    <span>{formatDate(event.startDate)} ~ {formatDate(event.endDate)}</span>
                                </div>
                            </div>
                        </div>

                        {/* Action Buttons */}
                        <div className="flex gap-2 mt-3">
                            <button
                                onClick={() => onAddToCourse?.(event)}
                                className="flex-1 py-2 bg-purple-500 text-white text-xs font-bold rounded-lg 
                                           flex items-center justify-center gap-1 hover:bg-purple-600 transition-colors"
                            >
                                <Plus className="w-3 h-3" />
                                코스에 추가
                            </button>
                            <a
                                href={`https://map.naver.com/v5/search/${encodeURIComponent(event.place)}`}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="py-2 px-3 bg-gray-100 text-gray-600 text-xs font-bold rounded-lg 
                                           flex items-center justify-center gap-1 hover:bg-gray-200 transition-colors"
                            >
                                <ExternalLink className="w-3 h-3" />
                                지도
                            </a>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default NearbyEvents;
