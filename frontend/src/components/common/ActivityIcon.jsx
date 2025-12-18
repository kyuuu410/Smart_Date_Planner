import React from 'react';
import { Utensils, Coffee, Gamepad2, MapPin } from 'lucide-react';

const ActivityIcon = ({ type, className }) => {
    switch (type) {
        case 'restaurant': return <Utensils className={className} />;
        case 'cafe': return <Coffee className={className} />;
        case 'activity': return <Gamepad2 className={className} />;
        default: return <MapPin className={className} />;
    }
};

export default ActivityIcon;
