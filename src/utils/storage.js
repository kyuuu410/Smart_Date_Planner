/**
 * LocalStorage utilities for saving and managing date courses
 */

const STORAGE_KEY = 'savedCourses';
const MAX_SAVED_COURSES = 10;

/**
 * Save a course to localStorage
 */
export const saveCourse = (course) => {
    try {
        const saved = getSavedCourses();
        const newCourse = {
            ...course,
            savedAt: new Date().toISOString(),
            id: Date.now()
        };

        // Add to beginning and limit to MAX_SAVED_COURSES
        saved.unshift(newCourse);
        const trimmed = saved.slice(0, MAX_SAVED_COURSES);

        localStorage.setItem(STORAGE_KEY, JSON.stringify(trimmed));
        return newCourse;
    } catch (error) {
        console.error('Error saving course:', error);
        return null;
    }
};

/**
 * Get all saved courses
 */
export const getSavedCourses = () => {
    try {
        const saved = localStorage.getItem(STORAGE_KEY);
        return saved ? JSON.parse(saved) : [];
    } catch (error) {
        console.error('Error getting saved courses:', error);
        return [];
    }
};

/**
 * Delete a course by ID
 */
export const deleteCourse = (id) => {
    try {
        const saved = getSavedCourses();
        const filtered = saved.filter(c => c.id !== id);
        localStorage.setItem(STORAGE_KEY, JSON.stringify(filtered));
        return true;
    } catch (error) {
        console.error('Error deleting course:', error);
        return false;
    }
};

/**
 * Check if a course is already saved
 */
export const isCourseSaved = (courseTitle) => {
    const saved = getSavedCourses();
    return saved.some(c => c.title === courseTitle);
};

/**
 * Clear all saved courses
 */
export const clearAllCourses = () => {
    try {
        localStorage.removeItem(STORAGE_KEY);
        return true;
    } catch (error) {
        console.error('Error clearing courses:', error);
        return false;
    }
};
