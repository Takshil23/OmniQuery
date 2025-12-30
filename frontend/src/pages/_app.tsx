import type { AppProps } from 'next/app'
import { ThemeProvider } from 'next-themes'
import { TooltipProvider } from '@/components/ui/tooltip'
import { AccessibilityProvider } from '@/contexts/accessibility-context'
import '@/styles/globals.css'
import '@/styles/accessibility.css'

export default function App({ Component, pageProps }: AppProps) {
  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
      <AccessibilityProvider>
        <TooltipProvider>
          <Component {...pageProps} />
        </TooltipProvider>
      </AccessibilityProvider>
    </ThemeProvider>
  )
} 