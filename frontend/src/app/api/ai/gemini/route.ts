import { NextRequest, NextResponse } from 'next/server';
import { GoogleGenerativeAI } from '@google/generative-ai';

interface Message {
  role: string;
  content: string;
}

// Load API key from environment variable
const API_KEY = process.env.GEMINI_API_KEY || '';

export async function POST(request: NextRequest) {
  if (!API_KEY) {
    return NextResponse.json(
      { error: 'GEMINI_API_KEY environment variable not set' },
      { status: 500 }
    );
  }

  try {
    const body = await request.json();
    const { messages, max_tokens: maxTokens, temperature, stream } = body;

    // Initialize Gemini client
    const genAI = new GoogleGenerativeAI(API_KEY);
    const model = genAI.getGenerativeModel({ model: 'gemini-pro' });

    // Format messages for Gemini 
    // (Gemini has different format than OpenAI)
    const formattedHistory = messages.map((message: Message) => {
      return {
        role: message.role === 'assistant' ? 'model' : message.role,
        parts: [{ text: message.content }]
      };
    });

    const chat = model.startChat({
      history: formattedHistory.slice(0, -1), // All except the last message
      generationConfig: {
        maxOutputTokens: maxTokens || 2048,
        temperature: temperature || 0.7,
      },
    });

    // Get the last message (user's query)
    const lastMessage = messages[messages.length - 1];

    if (stream) {
      // Set up streaming
      const streamResponse = new TransformStream();
      const writer = streamResponse.writable.getWriter();
      const encoder = new TextEncoder();

      // Process response in chunks
      chat.sendMessageStream(lastMessage.content)
        .then(async result => {
          const stream = result.stream;
          
          try {
            for await (const chunk of stream) {
              const content = chunk.text();
              const dataChunk = JSON.stringify({ content });
              await writer.write(encoder.encode(`data: ${dataChunk}\n\n`));
            }
            
            await writer.write(encoder.encode('data: [DONE]\n\n'));
          } catch (error) {
            console.error('Streaming error:', error);
            await writer.write(
              encoder.encode(`data: ${JSON.stringify({ error: 'Streaming error' })}\n\n`)
            );
          } finally {
            await writer.close();
          }
        })
        .catch(async error => {
          console.error('Stream processing error:', error);
          await writer.write(
            encoder.encode(`data: ${JSON.stringify({ error: String(error) })}\n\n`)
          );
          await writer.close();
        });

      return new NextResponse(streamResponse.readable, {
        headers: {
          'Content-Type': 'text/event-stream',
          'Cache-Control': 'no-cache',
          'Connection': 'keep-alive',
        },
      });
    } else {
      // Non-streaming response
      const result = await chat.sendMessage(lastMessage.content);
      const response = result.response;
      
      return NextResponse.json({ response: response.text() });
    }
  } catch (error) {
    console.error('Gemini API error:', error);
    return NextResponse.json(
      { error: error instanceof Error ? error.message : 'Failed to process request' },
      { status: 500 }
    );
  }
} 