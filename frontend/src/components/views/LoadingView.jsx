import React from 'react';
import { ChefHat } from 'lucide-react';

const LoadingView = ({ formData }) => (
    <div className="flex flex-col items-center justify-center min-h-[80vh] px-4 text-center">
        <div className="relative w-32 h-32 mb-8">
            <svg className="animate-spin w-full h-full text-rose-200" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <ChefHat className="absolute inset-0 m-auto w-10 h-10 text-rose-500 animate-bounce" />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 mb-3">AI 셰프가 코스를 요리 중...</h2>
        <p className="text-gray-500 mb-2">
            {formData.location}의 {formData.foodCategory} 맛집을 찾고 있습니다.
        </p>
        {formData.dislikedFood && (
            <p className="text-rose-500 text-sm font-medium bg-rose-50 px-3 py-1 rounded-full inline-block">
                ⚠️ '{formData.dislikedFood}' 제외 옵션 적용 중
            </p>
        )}
    </div>
);

export default LoadingView;
