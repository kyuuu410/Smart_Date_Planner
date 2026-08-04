import dotenv from 'dotenv';
dotenv.config();

const API_KEY = process.env.VITE_GEMINI_API_KEY;

async function listModels() {
    try {
        // There isn't a direct listModels method on the client instance in the JS SDK easily accessible in this context 
        // without using the model manager which might be different.
        // Actually, the error message suggests calling ListModels.
        // In the node SDK, it's often under a different manager.
        // Let's try a simple fetch to the REST API to list models, which is more reliable for debugging.

        const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models?key=${API_KEY}`);
        const data = await response.json();
        console.log("Available Models:");
        if (data.models) {
            data.models.forEach(m => console.log(m.name));
        } else {
            console.log(JSON.stringify(data, null, 2));
        }
    } catch (error) {
        console.error("Error listing models:", error);
    }
}

listModels();
