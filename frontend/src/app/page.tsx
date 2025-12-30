"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, LogIn, BookOpen } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";
import { Logo } from "@/components/Logo";
import { WelcomeMessage } from "@/components/WelcomeMessage";
import { useState, useEffect } from "react";
import OmniGuideModal from "@/components/OmniGuideModal";
import AccessibilityControls from "@/components/AccessibilityControls";

export default function HomePage() {
  const [isGuideOpen, setIsGuideOpen] = useState(false);
  
  // Listen for omniguide:open and omniguide:close events
  useEffect(() => {
    const handleOpenGuide = () => setIsGuideOpen(true);
    const handleCloseGuide = () => setIsGuideOpen(false);
    
    window.addEventListener("omniguide:open", handleOpenGuide);
    window.addEventListener("omniguide:close", handleCloseGuide);
    
    return () => {
      window.removeEventListener("omniguide:open", handleOpenGuide);
      window.removeEventListener("omniguide:close", handleCloseGuide);
    };
  }, []);
  
  return (
    <div className="flex flex-col min-h-screen">
      <header className="border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container flex h-16 items-center justify-between">
          <div className="flex items-center gap-6 font-bold">
            <Logo size="md" />
          </div>
          <nav className="flex items-center gap-4">
            <ThemeToggle />
            <Button 
              variant="neon" 
              size="sm" 
              withAnimation
              asChild
            >
              <Link href="/login" className="flex items-center">
                <LogIn className="mr-2 h-4 w-4" /> Login
              </Link>
            </Button>
            <Button 
              variant="neon" 
              size="sm" 
              withAnimation
              asChild
            >
              <Link href="/auth/register" className="flex items-center">
                Sign Up <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Button>
          </nav>
        </div>
      </header>

      <main className="flex-1 container">
        <WelcomeMessage />
        
        <section className="py-20 md:py-28 lg:py-32">
          <div className="container px-4 md:px-6">
            <div className="flex flex-col items-center space-y-4 text-center">
              <motion.div 
                className="space-y-2"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5 }}
              >
                <h1 className="text-4xl font-bold tracking-tighter sm:text-5xl md:text-6xl lg:text-7xl">
                  <span className="bg-gradient-to-r from-primary to-neon-blue inline-block text-transparent bg-clip-text">
                    OmniQuery
                  </span>
                </h1>
                <p className="mx-auto max-w-[700px] text-muted-foreground md:text-xl">
                  Where AI Sparks Conversations Beyond Imagination
                </p>
              </motion.div>
              <motion.div 
                className="space-x-4"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3, duration: 0.5 }}
              >
                <Button className="animate-float" variant="neon" size="lg" withAnimation asChild>
                  <Link href="/chat">
                    Try Now
                  </Link>
                </Button>
                <Button 
                  variant="neon" 
                  size="lg" 
                  withAnimation
                  onClick={() => setIsGuideOpen(true)}
                  className="flex items-center gap-2"
                >
                  <BookOpen className="h-5 w-5" /> Omni Guide
                </Button>
              </motion.div>
            </div>
          </div>
        </section>

        <section className="py-12 md:py-16 lg:py-20 border-t">
          <div className="container px-4 md:px-6">
            <div className="grid gap-12 md:grid-cols-3">
              <motion.div 
                className="flex flex-col items-center space-y-4 text-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5 }}
                viewport={{ once: true }}
              >
                <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                  <span className="text-2xl text-primary">🔍</span>
                </div>
                <h3 className="text-xl font-bold">Intelligent Search</h3>
                <p className="text-muted-foreground">
                  Powerful search capabilities with RAG technology to find what you need instantly.
                </p>
              </motion.div>
              <motion.div 
                className="flex flex-col items-center space-y-4 text-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.2 }}
                viewport={{ once: true }}
              >
                <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                  <span className="text-2xl text-primary">🔒</span>
                </div>
                <h3 className="text-xl font-bold">Secure & Private</h3>
                <p className="text-muted-foreground">
                  Your data stays private with end-to-end encryption and robust security.
                </p>
              </motion.div>
              <motion.div 
                className="flex flex-col items-center space-y-4 text-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.4 }}
                viewport={{ once: true }}
              >
                <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                  <span className="text-2xl text-primary">♿</span>
                </div>
                <h3 className="text-xl font-bold">Fully Accessible</h3>
                <p className="text-muted-foreground">
                  Designed for everyone with screen reader support and keyboard navigation.
                </p>
              </motion.div>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t py-6 md:py-8">
        <div className="container flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <p className="text-sm text-muted-foreground">
            © 2025 OmniQuery. All rights reserved.
          </p>
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <Link href="/terms">Terms</Link>
            <Link href="/privacy">Privacy</Link>
            <Link href="/accessibility">Accessibility</Link>
          </div>
        </div>
      </footer>
      
      {/* OmniGuide Modal */}
      <OmniGuideModal isOpen={isGuideOpen} onClose={() => setIsGuideOpen(false)} />
      
      {/* Accessibility Controls */}
      <AccessibilityControls position="fixed" />
    </div>
  );
} 