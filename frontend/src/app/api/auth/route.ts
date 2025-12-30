import { NextRequest, NextResponse } from 'next/server';

const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { action } = body;

    if (action === 'register') {
      const { name, email, password } = body;
      const response = await fetch(`${BACKEND_URL}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password }),
      });
      let data;
      try {
        data = await response.json();
      } catch (e) {
        data = {};
      }
      if (!response.ok) {
        return NextResponse.json({ error: data.detail || data.error || 'Registration failed' }, { status: response.status });
      }
      return NextResponse.json(data, { status: response.status });
    }

    if (action === 'login') {
      const { email, password } = body;
      const formData = new URLSearchParams();
      formData.append('username', email);
      formData.append('password', password);

      const response = await fetch(`${BACKEND_URL}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData.toString(),
      });
      let data;
      try {
        data = await response.json();
      } catch (e) {
        data = {};
      }
      if (!response.ok) {
        return NextResponse.json({ error: data.detail || data.error || 'Login failed' }, { status: response.status });
      }
      return NextResponse.json(data, { status: response.status });
    }

    return NextResponse.json({ error: 'Invalid action' }, { status: 400 });
  } catch (error) {
    console.error('Auth API error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
} 