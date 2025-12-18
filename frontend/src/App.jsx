import React, { useState } from 'react';
import { generateDateCourse, getNearbyCultureEvents, getDirections } from './services/api';
import InputView from './components/views/InputView';
import LoadingView from './components/views/LoadingView';
import ResultView from './components/views/ResultView';

const SmartDatePlanner = () => {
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
                } catch {
                    setNearbyEvents([]);
                }
            }
        } catch {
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

    const handleAddEventToCourse = async (event) => {
        // Find last place to calculate route from
        const places = result.steps.filter(s => s.type !== 'move');
        const lastPlace = places[places.length - 1];

        // Create new step from event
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

        // Calculate route if possible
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
            } catch {
                // Failed to calculate route, continue without it
            }
        }

        // Update state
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
                        onAddEventToCourse={handleAddEventToCourse}
                    />
                )}
            </div>
        </>
    );
};

export default SmartDatePlanner;