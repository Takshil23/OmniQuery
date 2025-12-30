import NextAuth, { DefaultSession } from 'next-auth';
import GoogleProvider from 'next-auth/providers/google';
import EmailProvider from 'next-auth/providers/email';
import CredentialsProvider from 'next-auth/providers/credentials';
import { PrismaAdapter } from '@auth/prisma-adapter';
import { PrismaClient } from '@prisma/client';
import { compare } from 'bcryptjs';

// Extend the built-in session types
declare module 'next-auth' {
  interface User {
    tier?: string;
  }
  interface Session {
    user: {
      id: string;
      tier: string;
      provider?: string;
    } & DefaultSession['user'];
  }
}

const prisma = new PrismaClient();

// Create authentication configuration
const handler = NextAuth({
  adapter: PrismaAdapter(prisma),
  providers: [
    EmailProvider({
      server: {
        host: process.env.EMAIL_SERVER_HOST,
        port: Number(process.env.EMAIL_SERVER_PORT),
        auth: {
          user: process.env.EMAIL_SERVER_USER,
          pass: process.env.EMAIL_SERVER_PASSWORD,
        },
      },
      from: process.env.EMAIL_FROM,
    }),
    CredentialsProvider({
      name: 'credentials',
      credentials: {
        email: { label: 'Email', type: 'email' },
        password: { label: 'Password', type: 'password' },
      },
      async authorize(credentials) {
        if (!credentials?.email || !credentials.password) {
          return null;
        }

        try {
          const user = await prisma.user.findUnique({
            where: { email: credentials.email },
          });

          if (!user || !user.password) {
            return null;
          }

          // Check if password matches
          const passwordMatch = await compare(credentials.password, user.password);
          if (!passwordMatch) {
            return null;
          }

          return {
            id: user.id,
            name: user.name,
            email: user.email,
            image: user.image,
            tier: user.tier,
          };
        } catch (error) {
          console.error('Authorization error:', error);
          return null;
        }
      },
    }),
  ],
  session: {
    strategy: 'jwt',
  },
  pages: {
    signIn: '/login',
    signOut: '/',
    error: '/error',
    verifyRequest: '/verify-request',
  },
  callbacks: {
    async jwt({ token, user, account }) {
      // Add user ID and subscription tier to JWT token
      if (user) {
        token.id = user.id;
        token.tier = user.tier || 'free';
      }
      
      // Include provider info in token
      if (account) {
        token.provider = account.provider;
      }
      
      return token;
    },
    async session({ session, token }) {
      // Add user ID and subscription tier to session
      if (token && session.user) {
        session.user.id = token.id as string;
        session.user.tier = (token.tier as string) || 'free';
        session.user.provider = token.provider as string;
      }
      
      return session;
    },
  },
});

export { handler as GET, handler as POST }; 