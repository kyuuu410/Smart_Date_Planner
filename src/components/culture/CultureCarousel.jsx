import React, { useEffect, useState } from 'react';
import { Calendar, MapPin, Clock, ChevronLeft, ChevronRight, Loader2, Palette } from 'lucide-react';
import { getTodayCultureEvents } from '../../services/api';

const CultureCarousel = ({ sido = "서울", onEventClick }) => {
    const [events, setEvents] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [scrollPosition, setScrollPosition] = useState(0);
    const containerRef = React.useRef(null);

    useEffect(() => {
        const fetchEvents = async () => {
            setIsLoading(true);
            const data = await getTodayCultureEvents(sido);
            setEvents(data.events || []);
            setIsLoading(false);
        };
        fetchEvents();
    }, [sido]);

    const scroll = (direction) => {
        if (!containerRef.current) return;
        const scrollAmount = 280;
        const newPosition = direction === 'left'
            ? scrollPosition - scrollAmount
            : scrollPosition + scrollAmount;
        containerRef.current.scrollTo({ left: newPosition, behavior: 'smooth' });
        setScrollPosition(newPosition);
    };

    const formatDate = (dateStr) => {
        if (!dateStr || dateStr.length !== 8) return dateStr;
        return `${dateStr.slice(4, 6)}.${dateStr.slice(6, 8)}`;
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

    if (isLoading) {
        return (
            <div className="w-full py-6">
                <div className="flex items-center gap-2 mb-4 px-1">
                    <div className="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                        <Palette className="w-4 h-4 text-purple-600" />
                    </div>
                    <h3 className="text-lg font-bold text-gray-800">오늘의 문화</h3>
                </div>
                <div className="flex gap-4 overflow-hidden">
                    {[1, 2, 3].map(i => (
                        <div key={i} className="flex-shrink-0 w-64 h-40 bg-gray-100 rounded-2xl animate-pulse" />
                    ))}
                </div>
            </div>
        );
    }

    if (events.length === 0) {
        return null; // Don't show section if no events
    }

    return (
        <div className="w-full py-6">
            {/* Header */}
            <div className="flex items-center justify-between mb-4 px-1">
                <div className="flex items-center gap-2">
                    <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center shadow-md">
                        <Palette className="w-4 h-4 text-white" />
                    </div>
                    <div>
                        <h3 className="text-lg font-bold text-gray-800">오늘의 문화</h3>
                        <p className="text-xs text-gray-500">{sido}에서 진행 중인 전시·공연</p>
                    </div>
                </div>
                <div className="flex gap-1">
                    <button
                        onClick={() => scroll('left')}
                        className="p-2 rounded-full bg-gray-100 hover:bg-gray-200 transition-colors"
                    >
                        <ChevronLeft className="w-4 h-4 text-gray-600" />
                    </button>
                    <button
                        onClick={() => scroll('right')}
                        className="p-2 rounded-full bg-gray-100 hover:bg-gray-200 transition-colors"
                    >
                        <ChevronRight className="w-4 h-4 text-gray-600" />
                    </button>
                </div>
            </div>

            {/* Carousel */}
            <div
                ref={containerRef}
                className="flex gap-4 overflow-x-auto no-scrollbar scroll-smooth pb-2"
                style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
            >
                {events.map((event, index) => (
                    <div
                        key={event.seq || index}
                        onClick={() => onEventClick?.(event)}
                        className="flex-shrink-0 w-64 bg-white rounded-2xl shadow-md border border-purple-100 overflow-hidden 
                                   hover:shadow-lg hover:border-purple-300 transition-all cursor-pointer group"
                    >
                        {/* Thumbnail */}
                        <div className="h-28 bg-gradient-to-br from-purple-100 to-pink-100 relative overflow-hidden">
                            {event.thumbnail ? (
                                <img
                                    src={event.thumbnail}
                                    alt={event.title}
                                    className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                                    onError={(e) => {
                                        e.target.style.display = 'none';
                                    }}
                                />
                            ) : (
                                <div className="w-full h-full flex items-center justify-center">
                                    <span className="text-4xl">{getRealmEmoji(event.realmName)}</span>
                                </div>
                            )}
                            {/* Realm badge */}
                            <div className="absolute top-2 left-2 px-2 py-1 bg-white/90 backdrop-blur-sm rounded-full 
                                            text-xs font-bold text-purple-700 flex items-center gap-1">
                                <span>{getRealmEmoji(event.realmName)}</span>
                                <span>{event.realmName}</span>
                            </div>
                        </div>

                        {/* Content */}
                        <div className="p-3">
                            <h4 className="font-bold text-sm text-gray-900 line-clamp-1 group-hover:text-purple-600 transition-colors">
                                {event.title}
                            </h4>
                            <div className="flex items-center gap-1 mt-1 text-xs text-gray-500">
                                <MapPin className="w-3 h-3" />
                                <span className="line-clamp-1">{event.place}</span>
                            </div>
                            <div className="flex items-center gap-1 mt-1 text-xs text-purple-600 font-medium">
                                <Calendar className="w-3 h-3" />
                                <span>{formatDate(event.startDate)} ~ {formatDate(event.endDate)}</span>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default CultureCarousel;
