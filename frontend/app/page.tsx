'use client'

import { useState, useEffect } from 'react'
import InputForm from '@/components/InputForm'
import ProgressPanel from '@/components/ProgressPanel'
import DataTable from '@/components/DataTable'
import TermsOfServiceModal from '@/components/TermsOfServiceModal'
import { useScraper } from '@/hooks/useScraper'
import { Globe, Zap, Database, Info } from 'lucide-react'

export default function Home() {
  const { 
    jobId, 
    status, 
    progress, 
    stage, 
    data, 
    error, 
    startScrape,
    isLoading 
  } = useScraper()

  const [showTOS, setShowTOS] = useState(false)
  const [tosAccepted, setTosAccepted] = useState(false)

  // Check if TOS has been accepted on component mount
  useEffect(() => {
    const accepted = localStorage.getItem('tos-accepted')
    if (accepted === 'true') {
      setTosAccepted(true)
    } else {
      setShowTOS(true)
    }
  }, [])

  const handleTOSAccept = () => {
    setTosAccepted(true)
    setShowTOS(false)
  }

  // Show TOS modal if not accepted
  if (!tosAccepted) {
    return (
      <TermsOfServiceModal 
        isOpen={showTOS} 
        onAccept={handleTOSAccept} 
      />
    )
  }

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white border-b border-gray-200">
        <div className="container-apple">
          <div className="flex items-center justify-between py-6">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-blue-600 rounded-lg">
                <Globe className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-display">Universal Website Scraper</h1>
                <p className="text-caption">Intelligent data extraction</p>
              </div>
            </div>
            
            {/* Info Button */}
            <button
              onClick={() => setShowTOS(true)}
              className="p-2 rounded-lg border border-gray-200 hover:bg-gray-50 transition-colors"
              title="View Terms of Service"
            >
              <Info className="w-5 h-5 text-gray-600" />
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="container-apple content-spacing">
        {/* Features Banner */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <div className="card card-interactive">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-gray-100 rounded-lg">
                <Globe className="w-5 h-5 text-gray-700" />
              </div>
              <div>
                <h3 className="text-subtitle">Smart Discovery</h3>
                <p className="text-caption">Auto-detect website structure</p>
              </div>
            </div>
          </div>

          <div className="card card-interactive">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-gray-100 rounded-lg">
                <Zap className="w-5 h-5 text-gray-700" />
              </div>
              <div>
                <h3 className="text-subtitle">AI-Powered</h3>
                <p className="text-caption">Intelligent data extraction</p>
              </div>
            </div>
          </div>

          <div className="card card-interactive">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-gray-100 rounded-lg">
                <Database className="w-5 h-5 text-gray-700" />
              </div>
              <div>
                <h3 className="text-subtitle">Multi-Format</h3>
                <p className="text-caption">JSON, CSV, or Table output</p>
              </div>
            </div>
          </div>
        </div>

        {/* Input Form */}
        <div className="mb-12">
          <InputForm onSubmit={startScrape} isLoading={isLoading} />
        </div>

        {/* Progress Panel */}
        {jobId && (
          <div className="mb-12">
            <ProgressPanel
              status={status}
              progress={progress}
              stage={stage}
              error={error}
            />
          </div>
        )}

        {/* Data Display */}
        {data && (
          <div>
            <DataTable data={data} />
          </div>
        )}

        {/* Empty State */}
        {!jobId && !isLoading && (
          <div className="text-center py-20">
            <h2 className="text-title mb-6">
              How to Use Universal Website Scraper
            </h2>
            <div className="max-w-4xl mx-auto">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="text-left">
                  <h3 className="text-subtitle mb-3">1. Enter URL</h3>
                  <p className="text-body text-gray-600 mb-4">
                    Paste any website URL you want to scrape data from. Our system works with most websites including e-commerce, directories, and business listings.
                  </p>
                </div>
                <div className="text-left">
                  <h3 className="text-subtitle mb-3">2. Add Keywords</h3>
                  <p className="text-body text-gray-600 mb-4">
                    Specify what data you want to extract (name, address, phone, email, etc.). Our AI uses these keywords to identify and extract relevant information.
                  </p>
                </div>
                <div className="text-left">
                  <h3 className="text-subtitle mb-3">3. Choose Format</h3>
                  <p className="text-body text-gray-600 mb-4">
                    Select your preferred output format: JSON for developers, CSV for spreadsheets, or Table for easy viewing. Download or copy your data instantly.
                  </p>
                </div>
              </div>
              
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
                  <div>
                    <p className="text-body text-blue-700 mb-2"><strong>Best Results:</strong> Use specific keywords like &quot;name, address, phone&quot; for business listings</p>
                    <p className="text-body text-blue-700"><strong>Large Sites:</strong> Adjust crawl depth (1-5) to control how many pages to analyze</p>
                  </div>
                  <div>
                    <p className="text-body text-blue-700 mb-2"><strong>Data Cleaning:</strong> Click the wand icon on any cell to clean messy data with AI</p>
                    <p className="text-body text-blue-700"><strong>Export Options:</strong> Download as CSV or copy individual cells for further processing</p>
                  </div>
                </div>
              </div>
              
              <p className="text-body text-gray-600">
                Ready to start? Enter a website URL above and watch our AI-powered system extract the data you need automatically.
              </p>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="mt-20 py-8 border-t border-gray-200">
        <div className="container-apple">
          <div className="text-center mb-6">
            <p className="text-caption mb-4">Built with modern technologies</p>
            <div className="flex flex-wrap justify-center gap-2">
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                FastAPI
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                Next.js
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                TypeScript
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                Tailwind CSS
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                OpenAI
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                Python
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                BeautifulSoup
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
                httpx
              </span>
            </div>
          </div>
          <div className="text-center">
            {/* Social Links */}
            <div className="flex justify-center gap-4 mb-4">
              <a 
                href="https://www.facebook.com/AntonioLuisASantos/" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-blue-600 transition-colors duration-200"
                aria-label="Facebook"
              >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/>
                </svg>
              </a>
              <a 
                href="https://www.instagram.com/0xlv1s_/" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-pink-600 transition-colors duration-200"
                aria-label="Instagram"
              >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
                </svg>
              </a>
              <a 
                href="https://www.linkedin.com/in/alasantos01/" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-blue-700 transition-colors duration-200"
                aria-label="LinkedIn"
              >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                </svg>
              </a>
            </div>
            
            <p className="text-small text-gray-400">
              Universal Website Scraper - AI-Powered Data Extraction
            </p>
          </div>
        </div>
      </footer>

      {/* Terms of Service Modal */}
      <TermsOfServiceModal 
        isOpen={showTOS} 
        onAccept={handleTOSAccept} 
      />
    </main>
  )
}

