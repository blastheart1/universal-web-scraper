import type { Metadata } from 'next'
import '../styles/globals.css'

export const metadata: Metadata = {
  title: 'Universal Website Scraper',
  description: 'AI-powered web scraping tool with intelligent data extraction',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body style={{ fontFamily: 'var(--font-family)' }}>{children}</body>
    </html>
  )
}

