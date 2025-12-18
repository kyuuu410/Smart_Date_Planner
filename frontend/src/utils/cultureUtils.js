/**
 * Culture-related utility functions
 * Shared between CultureCarousel and NearbyEvents components
 */

/**
 * Format date string from 'YYYYMMDD' to 'YYYY.MM.DD' or 'MM.DD'
 */
export const formatDateFull = (dateStr) => {
    if (!dateStr || dateStr.length !== 8) return dateStr;
    return `${dateStr.slice(0, 4)}.${dateStr.slice(4, 6)}.${dateStr.slice(6, 8)}`;
};

export const formatDateShort = (dateStr) => {
    if (!dateStr || dateStr.length !== 8) return dateStr;
    return `${dateStr.slice(4, 6)}.${dateStr.slice(6, 8)}`;
};

/**
 * Get emoji for cultural realm/category
 */
export const getRealmEmoji = (realm) => {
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
