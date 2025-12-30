export type AIModel = 
  | 'gemini-pro' 
  | 'gpt-3.5-turbo' 
  | 'gpt-4o' 
  | 'claude-3-opus' 
  | 'claude-3-sonnet' 
  | 'llama-3-70b';

export interface AIMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface AIServiceOptions {
  model: AIModel;
  messages: AIMessage[];
  maxTokens?: number;
  temperature?: number;
  stream?: boolean;
  apiKey?: string;
}

class AIService {
  private apiEndpoints = {
    gemini: '/api/ai/gemini',
    openai: '/api/ai/openai',
    groq: '/api/ai/groq',
    claude: '/api/ai/anthropic'
  };

  async generateResponse(options: AIServiceOptions, onStreamUpdate?: (text: string) => void) {
    const { model, messages, maxTokens = 2048, temperature = 0.7, stream = false } = options;
    
    // Determine which provider to use based on model
    const provider = this.getProviderFromModel(model);
    const endpoint = this.apiEndpoints[provider];
    
    try {
      if (stream && onStreamUpdate) {
        return this.streamResponse(endpoint, options, onStreamUpdate);
      } else {
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            model,
            messages,
            max_tokens: maxTokens,
            temperature,
          }),
        });

        if (!response.ok) {
          const error = await response.json();
          throw new Error(error.message || 'Failed to generate AI response');
        }

        const data = await response.json();
        return data.response;
      }
    } catch (error) {
      console.error('AI service error:', error);
      throw error;
    }
  }

  private async streamResponse(
    endpoint: string, 
    options: AIServiceOptions, 
    onUpdate: (text: string) => void
  ) {
    const { model, messages, maxTokens = 2048, temperature = 0.7 } = options;
    
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model,
          messages,
          max_tokens: maxTokens,
          temperature,
          stream: true,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.message || 'Failed to generate AI response');
      }

      const reader = response.body?.getReader();
      if (!reader) throw new Error('Response body is not readable');

      let fullText = '';
      const decoder = new TextDecoder();

      const processText = async () => {
        const { done, value } = await reader.read();
        
        if (done) {
          return fullText;
        }
        
        const chunk = decoder.decode(value);
        try {
          const lines = chunk.split('\n').filter(line => line.trim() !== '');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6);
              if (data === '[DONE]') return fullText;
              
              try {
                const parsed = JSON.parse(data);
                if (parsed.content) {
                  fullText += parsed.content;
                  onUpdate(fullText);
                }
              } catch (e) {
                console.error('Error parsing streaming data:', e);
              }
            }
          }
        } catch (e) {
          console.error('Error processing streaming chunk:', e);
        }
        
        return processText();
      };

      return await processText();
    } catch (error) {
      console.error('AI streaming error:', error);
      throw error;
    }
  }

  private getProviderFromModel(model: AIModel): 'gemini' | 'openai' | 'groq' | 'claude' {
    if (model.startsWith('gemini')) return 'gemini';
    if (model.startsWith('gpt')) return 'openai';
    if (model.startsWith('claude')) return 'claude';
    if (model.startsWith('llama')) return 'groq';
    return 'gemini'; // Default fallback
  }

  // Get available models based on subscription tier
  getAvailableModels(tier: 'free' | 'premium' | 'enterprise' = 'free'): AIModel[] {
    switch (tier) {
      case 'free':
        return ['gemini-pro'];
      case 'premium':
        return ['gemini-pro', 'gpt-3.5-turbo', 'claude-3-sonnet'];
      case 'enterprise':
        return ['gemini-pro', 'gpt-3.5-turbo', 'gpt-4o', 'claude-3-opus', 'claude-3-sonnet', 'llama-3-70b'];
      default:
        return ['gemini-pro'];
    }
  }
}

export const aiService = new AIService(); 