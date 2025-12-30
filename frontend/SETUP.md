# OmniQuery Setup Instructions

This document provides detailed setup instructions for implementing all features of the OmniQuery application, including authentication, AI model integration, and accessibility features.

## 1. Environment Setup

Create a `.env.local` file in the root of your frontend directory with the following variables:

```
# NextAuth.js
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-nextauth-secret-change-this

# Database
DATABASE_URL="postgresql://username:password@localhost:5432/omniquery"

# Authentication Providers
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret

# Email Provider
EMAIL_SERVER_HOST=smtp.example.com
EMAIL_SERVER_PORT=587
EMAIL_SERVER_USER=your-email-username
EMAIL_SERVER_PASSWORD=your-email-password
EMAIL_FROM=no-reply@example.com

# AI Model API Keys
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
GROQ_API_KEY=your-groq-api-key
```

## 2. Database Setup with Prisma

1. Install dependencies:
   ```
   npm install
   ```

2. Generate Prisma client:
   ```
   npx prisma generate
   ```

3. Create a `prisma/schema.prisma` file with the following content:

```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

model User {
  id            String    @id @default(cuid())
  name          String?
  email         String?   @unique
  password      String?
  emailVerified DateTime?
  image         String?
  tier          String    @default("free")
  accounts      Account[]
  sessions      Session[]
  createdAt     DateTime  @default(now())
  updatedAt     DateTime  @updatedAt
}

model Account {
  id                String   @id @default(cuid())
  userId            String
  type              String
  provider          String
  providerAccountId String
  refresh_token     String?  @db.Text
  access_token      String?  @db.Text
  expires_at        Int?
  token_type        String?
  scope             String?
  id_token          String?  @db.Text
  session_state     String?
  user              User     @relation(fields: [userId], references: [id], onDelete: Cascade)
  createdAt         DateTime @default(now())
  updatedAt         DateTime @updatedAt

  @@unique([provider, providerAccountId])
}

model Session {
  id           String   @id @default(cuid())
  sessionToken String   @unique
  userId       String
  expires      DateTime
  user         User     @relation(fields: [userId], references: [id], onDelete: Cascade)
  createdAt    DateTime @default(now())
  updatedAt    DateTime @updatedAt
}

model VerificationToken {
  identifier String
  token      String   @unique
  expires    DateTime
  createdAt  DateTime @default(now())
  updatedAt  DateTime @updatedAt

  @@unique([identifier, token])
}

model ChatMessage {
  id        String   @id @default(cuid())
  role      String
  content   String   @db.Text
  userId    String
  sessionId String
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}

model ChatSession {
  id        String   @id @default(cuid())
  title     String
  userId    String
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}
```

4. Run the initial migration:
   ```
   npx prisma migrate dev --name init
   ```

## 3. Authentication Setup

1. Create OAuth credentials:
   - Google: https://console.cloud.google.com/
   - GitHub: https://github.com/settings/developers

2. Update your `.env.local` file with the client IDs and secrets.

## 4. AI Model API Keys

Obtain API keys from the following services:

1. Gemini: https://ai.google.dev/
2. OpenAI: https://platform.openai.com/
3. Anthropic (Claude): https://www.anthropic.com/
4. Groq: https://groq.com/

## 5. Customizing Branding

### Logo
1. Replace the file `/public/logo.svg` with your own logo
2. Follow instructions in `/public/custom-logo.md`

### Avatar
1. Add your custom avatar image to `/public/custom-avatar.png`
2. Follow instructions in `/public/custom-avatar.md`

### Favicon
1. Replace the file `/public/favicon.svg` with your own favicon
2. Follow instructions in `/public/custom-favicon.md`

## 6. Running the Application

1. Install dependencies:
   ```
   npm install
   ```

2. Run the development server:
   ```
   npm run dev
   ```

3. Open [http://localhost:3000](http://localhost:3000) to see your application.

## 7. Accessibility Features

The application includes these accessibility features:
- Voice input for hands-free operation
- Text-to-speech for message reading
- Keyboard navigation
- ARIA attributes for screen readers
- High contrast mode

## 8. Production Deployment

1. Build the application:
   ```
   npm run build
   ```

2. Deploy to your chosen hosting provider (Vercel recommended).
3. Set up environment variables in your hosting provider dashboard.
4. Configure your database connection.
5. Set up a proper domain and SSL certificate.

## Troubleshooting

If you encounter any issues:

1. Check that all environment variables are correctly set
2. Verify API keys are valid and not expired
3. Check database connection
4. Review browser console for errors
5. Check server logs for API errors 