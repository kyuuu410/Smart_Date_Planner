/**
 * Cost calculation utilities with category-based pricing
 */

// Category-based price ranges (in KRW)
const CATEGORY_PRICES = {
    // Restaurants
    '한식': { min: 12000, mid: 20000, max: 40000 },
    '양식': { min: 18000, mid: 35000, max: 70000 },
    '일식': { min: 15000, mid: 30000, max: 60000 },
    '중식': { min: 10000, mid: 18000, max: 35000 },
    '이탈리안': { min: 20000, mid: 40000, max: 80000 },
    '프렌치': { min: 30000, mid: 60000, max: 120000 },
    '스테이크': { min: 25000, mid: 50000, max: 100000 },
    '파스타': { min: 15000, mid: 25000, max: 45000 },
    '피자': { min: 12000, mid: 20000, max: 35000 },
    '브런치': { min: 15000, mid: 22000, max: 35000 },
    '뷔페': { min: 20000, mid: 35000, max: 60000 },

    // Cafes
    '카페': { min: 5000, mid: 8000, max: 15000 },
    '디저트': { min: 6000, mid: 10000, max: 18000 },
    '베이커리': { min: 5000, mid: 9000, max: 15000 },
    '커피': { min: 4000, mid: 7000, max: 12000 },
    '브런치카페': { min: 12000, mid: 18000, max: 28000 },

    // Activities
    '영화관': { min: 12000, mid: 14000, max: 18000 },
    '박물관': { min: 5000, mid: 10000, max: 15000 },
    '미술관': { min: 8000, mid: 12000, max: 20000 },
    '전시': { min: 10000, mid: 15000, max: 25000 },
    '공원': { min: 0, mid: 0, max: 0 },
    '산책로': { min: 0, mid: 0, max: 0 },
    '놀이공원': { min: 40000, mid: 50000, max: 60000 },
};

// Location-based price multipliers
const LOCATION_MULTIPLIERS = {
    '강남': 1.3,
    '청담': 1.4,
    '압구정': 1.3,
    '한남': 1.3,
    '성수': 1.2,
    '연남': 1.15,
    '홍대': 1.1,
    '이태원': 1.2,
    '여의도': 1.15,
    '잠실': 1.1,
    '명동': 1.2,
    '종로': 1.0,
    '신촌': 1.0,
    '대학로': 1.0,
};

/**
 * Get price for a category based on budget level
 */
const getCategoryPrice = (category, budget) => {
    // Find matching category
    let priceRange = null;

    for (const [key, range] of Object.entries(CATEGORY_PRICES)) {
        if (category && category.includes(key)) {
            priceRange = range;
            break;
        }
    }

    // Default prices if category not found
    if (!priceRange) {
        priceRange = { min: 10000, mid: 20000, max: 40000 };
    }

    // Select price based on budget (숫자 기준)
    const budgetAmount = typeof budget === 'number' ? budget : parseInt(budget) || 80000;

    // 예산에 따라 가격대 선택
    // 5만원 이하: min, 5-10만원: mid, 10만원 이상: max
    if (budgetAmount <= 50000) {
        return priceRange.min;
    } else if (budgetAmount <= 100000) {
        return priceRange.mid;
    } else {
        return priceRange.max;
    }
};

/**
 * Get location multiplier
 */
const getLocationMultiplier = (location) => {
    if (!location) return 1.0;

    for (const [area, multiplier] of Object.entries(LOCATION_MULTIPLIERS)) {
        if (location.includes(area)) {
            return multiplier;
        }
    }

    return 1.0;
};

/**
 * Calculate total estimated cost for a date course
 */
export const calculateTotalCost = (steps, routeSegments, formData, location = '') => {
    const costs = {
        food: 0,
        cafe: 0,
        transport: 0,
        activity: 0
    };

    const locationMultiplier = getLocationMultiplier(location);
    const restaurantBudget = formData?.restaurantBudget || 50000;
    const cafeBudget = formData?.cafeBudget || 20000;

    // Calculate costs based on step types and categories
    steps.forEach(step => {
        // Skip move type steps
        if (step.type === 'move') return;

        let price = 0;

        // Use actual price if available
        if (step.estimatedPrice && step.estimatedPrice > 0) {
            price = step.estimatedPrice;
            console.log(`💰 Using actual price for ${step.name}: ${price}원`);
        } else if (step.type === 'restaurant') {
            // Restaurant: use input budget as fallback
            price = restaurantBudget;
            console.log(`📊 Using budget for ${step.name}: ${price}원`);
        } else if (step.type === 'cafe') {
            // Cafe: use input budget as fallback
            price = cafeBudget;
            console.log(`📊 Using budget for ${step.name}: ${price}원`);
        } else if (step.type === 'activity') {
            const category = step.category || '';
            price = Math.round(getCategoryPrice(category, restaurantBudget + cafeBudget) * locationMultiplier);
            if (price <= 0) {
                console.log(`⚠️ No actual price for activity ${step.name}, skipping`);
                return;
            }
            console.log(`📊 Using category fallback for ${step.name}: ${price}원`);
        }

        switch (step.type) {
            case 'restaurant':
                costs.food += price;
                break;
            case 'cafe':
                costs.cafe += price;
                break;
            case 'activity':
                costs.activity += price;
                break;
            default:
                break;
        }
    });

    // Calculate transport costs from route segments
    if (routeSegments && Array.isArray(routeSegments)) {
        routeSegments.forEach(segment => {
            // Kakao API provides taxiFare in the segment
            costs.transport += segment.taxiFare || 0;
        });
    }

    const total = costs.food + costs.cafe + costs.transport + costs.activity;

    return {
        breakdown: costs,
        total: total,
        budget: {
            restaurant: restaurantBudget,
            cafe: cafeBudget,
            total: restaurantBudget + cafeBudget
        }
    };
};

/**
 * Format cost to Korean Won string
 */
export const formatCost = (amount) => {
    if (amount >= 10000) {
        const man = Math.floor(amount / 10000);
        const remainder = amount % 10000;
        if (remainder === 0) {
            return `${man}만원`;
        }
        const chun = Math.round(remainder / 1000);
        if (chun === 0) {
            return `${man}만원`;
        }
        return `${man}만 ${chun}천원`;
    } else if (amount >= 1000) {
        return `${Math.round(amount / 1000)}천원`;
    }
    return `${amount}원`;
};

/**
 * Check if cost exceeds budget (분리된 예산 기준)
 */
export const isBudgetExceeded = (costData) => {
    if (!costData || !costData.budget) return false;

    const { breakdown, budget } = costData;

    // 식사+카페 비용이 예산 초과하면 경고
    const mealCafeCost = (breakdown.food || 0) + (breakdown.cafe || 0);
    return mealCafeCost > budget.total;
};
