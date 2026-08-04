import React, { useEffect, useRef, useState } from 'react';
import { Loader2 } from 'lucide-react';

const KakaoMap = ({ places, routeSegments, selectedPlaceId, onSelectPlace }) => {
    const mapContainer = useRef(null);
    const mapRef = useRef(null);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState(null);

    // Initialize map
    useEffect(() => {
        const initMap = () => {
            if (!mapContainer.current) return;

            // Check if Kakao Maps API is loaded
            if (!window.kakao) {
                console.log('⏳ Waiting for Kakao object...');
                setTimeout(initMap, 500);
                return;
            }

            // When autoload=false, we must use kakao.maps.load
            window.kakao.maps.load(() => {
                if (!mapContainer.current) return;

                try {
                    const mapOptions = {
                        center: new window.kakao.maps.LatLng(37.5665, 126.9780),
                        level: 5
                    };

                    const map = new window.kakao.maps.Map(mapContainer.current, mapOptions);
                    mapRef.current = map;
                    setIsLoading(false);
                    console.log('✅ Kakao Map initialized successfully');
                } catch (err) {
                    console.error('Map initialization error:', err);
                    setError('지도 초기화 중 오류가 발생했습니다: ' + err.message);
                    setIsLoading(false);
                }
            });
        };

        initMap();
    }, []);

    // Store references to overlays for cleanup
    const markersRef = useRef([]);
    const polylinesRef = useRef([]);
    const labelsRef = useRef([]);

    // Update map content when data changes
    useEffect(() => {
        console.log('🔄 KakaoMap useEffect triggered');
        console.log('  - isLoading:', isLoading);
        console.log('  - mapRef.current:', !!mapRef.current);
        console.log('  - window.kakao:', !!window.kakao);
        console.log('  - places:', places);
        console.log('  - routeSegments:', routeSegments);

        // Wait for map to be fully loaded
        if (isLoading || !mapRef.current || !window.kakao) {
            console.log('⏳ Map is still loading, skipping content update');
            return;
        }

        if (!places || places.length === 0) {
            console.warn('⚠️ No places data to display');
            return;
        }

        const map = mapRef.current;

        // Cleanup existing overlays
        markersRef.current.forEach(overlay => overlay.setMap(null));
        polylinesRef.current.forEach(polyline => polyline.setMap(null));
        labelsRef.current.forEach(label => label.setMap(null));

        markersRef.current = [];
        polylinesRef.current = [];
        labelsRef.current = [];



        // Add markers
        places.forEach((place, index) => {
            const position = new window.kakao.maps.LatLng(place.lat, place.lng);

            // Create DOM element for marker content
            const content = document.createElement('div');
            content.style.background = selectedPlaceId === place.id ? '#fb7185' : '#fff';
            content.style.color = selectedPlaceId === place.id ? '#fff' : '#fb7185';
            content.style.border = '2px solid #fb7185';
            content.style.borderRadius = '50%';
            content.style.width = '32px';
            content.style.height = '32px';
            content.style.display = 'flex';
            content.style.alignItems = 'center';
            content.style.justifyContent = 'center';
            content.style.fontWeight = 'bold';
            content.style.fontSize = '14px';
            content.style.boxShadow = '0 2px 8px rgba(0,0,0,0.2)';
            content.style.cursor = 'pointer';
            content.innerText = (index + 1).toString();

            // Add click event
            if (onSelectPlace) {
                content.onclick = () => onSelectPlace(place.id);
            }

            const customOverlay = new window.kakao.maps.CustomOverlay({
                position: position,
                content: content,
                yAnchor: 0.5
            });

            customOverlay.setMap(map);
            markersRef.current.push(customOverlay);
        });

        // Draw route segments with styles based on transport mode
        if (routeSegments && routeSegments.length > 0) {
            console.log(`✅ Drawing ${routeSegments.length} route segments`, routeSegments);

            // Mode-based styling
            const getModeStyle = (mode) => {
                switch (mode) {
                    case 'walk':
                        return { color: '#22c55e', style: 'shortdash', icon: '🚶' }; // Green dashed
                    case 'transit':
                        return { color: '#f97316', style: 'shortdot', icon: '🚇' }; // Orange dotted
                    case 'car':
                    default:
                        return { color: '#3b82f6', style: 'solid', icon: '🚗' }; // Blue solid
                }
            };

            routeSegments.forEach((segment, index) => {
                if (!segment.path || segment.path.length === 0) {
                    console.warn(`⚠️ Segment ${index} has no path data`);
                    return;
                }

                console.log(`📍 Segment ${index} mode: ${segment.mode}, path sample:`, segment.path[0]);

                const path = segment.path.map(coord => {
                    // Ensure coords are numbers
                    const lat = parseFloat(coord[1]);
                    const lng = parseFloat(coord[0]);
                    return new window.kakao.maps.LatLng(lat, lng);
                });

                // Get style based on mode
                const modeStyle = getModeStyle(segment.mode);

                // Draw polyline with mode-specific styling
                const polyline = new window.kakao.maps.Polyline({
                    path: path,
                    strokeWeight: segment.mode === 'walk' ? 4 : 5,
                    strokeColor: modeStyle.color,
                    strokeOpacity: 0.85,
                    strokeStyle: modeStyle.style
                });

                polyline.setMap(map);
                polylinesRef.current.push(polyline);

                // Add time/distance label with mode icon
                if (path.length > 0) {
                    const midPoint = path[Math.floor(path.length / 2)];
                    const timeMin = Math.round(segment.duration / 60);
                    const distanceKm = (segment.distance / 1000).toFixed(1);

                    const labelContent = `<div style="
                        background: white;
                        border: 2px solid ${modeStyle.color};
                        border-radius: 12px;
                        padding: 4px 8px;
                        font-size: 11px;
                        font-weight: bold;
                        color: ${modeStyle.color};
                        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
                        white-space: nowrap;
                    ">${modeStyle.icon} ${timeMin}분 · ${distanceKm}km</div>`;

                    const label = new window.kakao.maps.CustomOverlay({
                        position: midPoint,
                        content: labelContent
                    });

                    label.setMap(map);
                    labelsRef.current.push(label);
                }
            });
        }

        // Fit bounds
        if (places.length > 0) {
            const bounds = new window.kakao.maps.LatLngBounds();
            places.forEach(place => {
                bounds.extend(new window.kakao.maps.LatLng(place.lat, place.lng));
            });
            map.setBounds(bounds);
        }

        // Show name overlay for selected place
        if (selectedPlaceId) {
            const selectedPlace = places.find(p => p.id === selectedPlaceId);
            if (selectedPlace) {
                const position = new window.kakao.maps.LatLng(selectedPlace.lat, selectedPlace.lng);
                const content = document.createElement('div');
                content.style.padding = '8px 12px';
                content.style.background = 'white';
                content.style.borderRadius = '8px';
                content.style.border = '1px solid #fb7185';
                content.style.boxShadow = '0 2px 6px rgba(0,0,0,0.1)';
                content.style.fontSize = '12px';
                content.style.fontWeight = 'bold';
                content.style.color = '#333';
                content.style.whiteSpace = 'nowrap';
                content.style.position = 'relative';
                content.style.bottom = '40px'; // Move up above the marker
                content.innerText = selectedPlace.name;

                // Add a small arrow at the bottom
                const arrow = document.createElement('div');
                arrow.style.position = 'absolute';
                arrow.style.bottom = '-6px';
                arrow.style.left = '50%';
                arrow.style.transform = 'translateX(-50%)';
                arrow.style.width = '0';
                arrow.style.height = '0';
                arrow.style.borderLeft = '6px solid transparent';
                arrow.style.borderRight = '6px solid transparent';
                arrow.style.borderTop = '6px solid #fb7185';
                content.appendChild(arrow);

                const overlay = new window.kakao.maps.CustomOverlay({
                    position: position,
                    content: content,
                    yAnchor: 1
                });
                overlay.setMap(map);
                markersRef.current.push(overlay); // Add to cleanup list
            }
        }

    }, [places, routeSegments, selectedPlaceId, onSelectPlace, isLoading]);

    return (
        <div className="relative w-full h-full">
            {isLoading && (
                <div className="absolute inset-0 z-10 flex items-center justify-center bg-gray-50">
                    <Loader2 className="w-8 h-8 text-rose-500 animate-spin" />
                </div>
            )}

            {error && (
                <div className="absolute inset-0 z-20 flex items-center justify-center bg-gray-50">
                    <div className="text-center">
                        <p className="text-red-500 mb-2">❌ {error}</p>
                        <button
                            onClick={() => window.location.reload()}
                            className="text-sm text-rose-500 hover:underline"
                        >
                            새로고침
                        </button>
                    </div>
                </div>
            )}

            <div ref={mapContainer} style={{ width: '100%', height: '100%' }} />
        </div>
    );
};

export default KakaoMap;
