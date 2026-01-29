import { GoogleGenAI, Type } from "@google/genai";
import { GalaxyMetadata, GalaxyType } from "../types";

/**
 * Robustly retrieve the API key from possible environments.
 * - process.env.API_KEY (Gemini/Node environment)
 * - import.meta.env.VITE_API_KEY (Vite local development if you have a .env file)
 */
const getSafeApiKey = (): string => {
  try {
    // Check injected process.env (Gemini platform)
    if (typeof process !== 'undefined' && process.env?.API_KEY) {
      return process.env.API_KEY;
    }
    // Check Vite environment variables (local dev)
    if (typeof import.meta !== 'undefined' && (import.meta as any).env?.VITE_API_KEY) {
      return (import.meta as any).env.VITE_API_KEY;
    }
  } catch (e) {
    // Environment access error
  }
  return "";
};

const apiKey = getSafeApiKey();
const ai = new GoogleGenAI({ apiKey: apiKey });

export const getScientificInsight = async (queryType: string, neighbors: GalaxyMetadata[]) => {
  const prompt = `As an astrophysicist at the Antariksh Observatory, analyze the relationship between a query galaxy (Type: ${queryType}) and its retrieved neighbors: ${neighbors.map(n => `${n.name} (${n.type})`).join(', ')}. 
  Provide a concise scientific summary (max 150 words) regarding the morphological coherence of this neighborhood, possible evolutionary links, and environmental factors suggested by their clustering.`;

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-3-flash-preview',
      contents: prompt,
      config: {
        temperature: 0.7,
        topP: 0.9,
      }
    });
    return response.text || "No insights available at this time.";
  } catch (error) {
    console.error("Gemini Insight Error:", error);
    return "The AI Intelligence module is currently offline or recalibrating.";
  }
};

export const classifyGalaxyImage = async (base64Image: string): Promise<{ type: GalaxyType, confidence: number, analysis: string }> => {
  const prompt = "Analyze this galaxy image and classify its morphology (Spiral, Elliptical, Lenticular, Irregular, or Barred Spiral). Return the result in a structured format.";
  
  try {
    const response = await ai.models.generateContent({
      model: 'gemini-3-flash-preview',
      contents: {
        parts: [
          { inlineData: { mimeType: 'image/jpeg', data: base64Image } },
          { text: prompt }
        ]
      },
      config: {
        responseMimeType: "application/json",
        responseSchema: {
          type: Type.OBJECT,
          properties: {
            type: { type: Type.STRING, description: "The classification type" },
            confidence: { type: Type.NUMBER, description: "Confidence score 0-1" },
            analysis: { type: Type.STRING, description: "Detailed morphological analysis" }
          },
          required: ["type", "confidence", "analysis"]
        }
      }
    });
    
    const result = JSON.parse(response.text || '{}');
    return {
      type: (result.type as GalaxyType) || GalaxyType.SPIRAL,
      confidence: result.confidence || 0.8,
      analysis: result.analysis || "Standard morphological features detected."
    };
  } catch (error) {
    console.error("Gemini Classification Error:", error);
    return {
      type: GalaxyType.SPIRAL,
      confidence: 0.5,
      analysis: "Automatic classification failed. Defaulting to standard model."
    };
  }
};