const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const generateDateCourse = async (formData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/courses/generate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(formData),
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || "Failed to generate course");
    }

    return await response.json();
  } catch (error) {
    console.error("Error generating date course:", error);
    throw error;
  }
};

// Culture API functions
export const getTodayCultureEvents = async (sido = "서울") => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/culture/today?sido=${encodeURIComponent(sido)}`);
    if (!response.ok) {
      throw new Error("Failed to fetch today's events");
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching today's culture events:", error);
    return { events: [], total: 0 };
  }
};

export const getNearbyCultureEvents = async (lat, lng, radius = 3) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/culture/nearby?lat=${lat}&lng=${lng}&radius=${radius}`
    );
    if (!response.ok) {
      throw new Error("Failed to fetch nearby events");
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching nearby culture events:", error);
    return { events: [], total: 0 };
  }
};

export const getCultureEvents = async (sido, options = {}) => {
  try {
    const params = new URLSearchParams({ sido });
    if (options.category) params.append("category", options.category);
    if (options.fromDate) params.append("from_date", options.fromDate);
    if (options.toDate) params.append("to_date", options.toDate);
    if (options.numRows) params.append("num_rows", options.numRows);

    const response = await fetch(`${API_BASE_URL}/api/culture/events?${params}`);
    if (!response.ok) {
      throw new Error("Failed to fetch culture events");
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching culture events:", error);
    return { events: [], total: 0 };
  }
};

export const getCultureCategories = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/culture/categories`);
    if (!response.ok) {
      throw new Error("Failed to fetch categories");
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching culture categories:", error);
    return { categories: [] };
  }
};

// Get directions between two points
export const getDirections = async (startLng, startLat, endLng, endLat, mode = "차량") => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/directions?` +
      `start_lng=${startLng}&start_lat=${startLat}&` +
      `end_lng=${endLng}&end_lat=${endLat}&mode=${encodeURIComponent(mode)}`
    );
    if (!response.ok) {
      return null;
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching directions:", error);
    return null;
  }
};
