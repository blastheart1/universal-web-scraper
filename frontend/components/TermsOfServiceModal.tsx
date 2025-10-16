import React from 'react'
import { X, FileText, Shield, AlertTriangle } from 'lucide-react'

interface TermsOfServiceModalProps {
  isOpen: boolean
  onAccept: () => void
}

export default function TermsOfServiceModal({ isOpen, onAccept }: TermsOfServiceModalProps) {
  if (!isOpen) return null

  const handleAccept = () => {
    // Store acceptance in localStorage
    localStorage.setItem('tos-accepted', 'true')
    localStorage.setItem('tos-accepted-date', new Date().toISOString())
    onAccept()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-80">
      <div className="max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden card card-elevated">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-600 rounded-lg">
              <FileText className="w-5 h-5 text-white" />
            </div>
            <h2 className="text-title">Terms of Service</h2>
          </div>
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-yellow-600" />
            <span className="text-caption font-medium text-yellow-600">Required</span>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          <div className="space-y-6">
            {/* Introduction */}
            <div>
              <h3 className="text-subtitle mb-3">Universal Website Scraper - Terms of Service</h3>
              <p className="text-body text-gray-600">
                Please read these Terms of Service carefully before using our AI-powered web scraping tool. 
                By using this service, you agree to be bound by these terms.
              </p>
            </div>

            {/* 1. Service Description */}
            <div>
              <h4 className="text-subtitle mb-3">1. Service Description</h4>
              <p className="text-body mb-2 text-gray-600">
                Universal Website Scraper is an AI-powered tool that extracts data from websites using:
              </p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li className="text-body text-gray-600">
                  Python-based web crawling and HTML parsing
                </li>
                <li className="text-body text-gray-600">
                  AI analysis for intelligent data extraction and structuring
                </li>
                <li className="text-body text-gray-600">
                  Universal pattern recognition for various website types
                </li>
                <li className="text-body text-gray-600">
                  Real-time processing with progress tracking
                </li>
              </ul>
            </div>

            {/* 2. Acceptable Use */}
            <div>
              <h4 className="text-subtitle mb-3">2. Acceptable Use Policy</h4>
              <div className="space-y-3">
                <div className="p-4 rounded-lg bg-green-50 border border-green-200">
                  <h5 className="font-medium mb-2 text-green-800">✅ You MAY use this service to:</h5>
                  <ul className="list-disc list-inside space-y-1">
                    <li className="text-caption text-green-700">
                      Extract publicly available data for research, analysis, or personal use
                    </li>
                    <li className="text-caption text-green-700">
                      Scrape data from websites you own or have permission to access
                    </li>
                    <li className="text-caption text-green-700">
                      Use extracted data for legitimate business purposes
                    </li>
                    <li className="text-caption text-green-700">
                      Respect website robots.txt files (which specify what can be scraped) and rate limits
                    </li>
                  </ul>
                </div>
                
                <div className="p-4 rounded-lg bg-red-50 border border-red-200">
                  <h5 className="font-medium mb-2 text-red-800">❌ You MUST NOT use this service to:</h5>
                  <ul className="list-disc list-inside space-y-1">
                    <li className="text-caption text-red-700">
                      Violate any website&apos;s Terms of Service or robots.txt file restrictions
                    </li>
                    <li className="text-caption text-red-700">
                      Scrape personal data without explicit consent
                    </li>
                    <li className="text-caption text-red-700">
                      Overload servers with excessive requests
                    </li>
                    <li className="text-caption text-red-700">
                      Use for illegal activities or copyright infringement
                    </li>
                    <li className="text-caption text-red-700">
                      Scrape data behind authentication without authorization
                    </li>
                  </ul>
                </div>
              </div>
            </div>

            {/* 3. Data and Privacy */}
            <div>
              <h4 className="text-subtitle mb-3">3. Data Handling and Privacy</h4>
              <div className="space-y-2">
                <p className="text-body text-gray-600">
                  <strong>Data Processing:</strong> All scraping operations are performed in real-time. We do not store your scraped data permanently on our servers.
                </p>
                <p className="text-body text-gray-600">
                  <strong>AI Analysis:</strong> Your scraped content may be processed by OpenAI for intelligent extraction and structuring.
                </p>
                <p className="text-body text-gray-600">
                  <strong>User Data:</strong> We may collect usage statistics and error logs to improve our service.
                </p>
              </div>
            </div>

            {/* 4. Rate Limits and Usage */}
            <div>
              <h4 className="text-subtitle mb-3">4. Rate Limits and Usage</h4>
              <p className="text-body mb-2 text-gray-600">
                This service includes built-in rate limiting to ensure responsible usage:
              </p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li className="text-body text-gray-600">
                  OpenAI API rate limits apply for AI processing
                </li>
                <li className="text-body text-gray-600">
                  Automatic delays between requests to prevent server overload
                </li>
                <li className="text-body text-gray-600">
                  Maximum crawl depth limits to prevent excessive resource usage
                </li>
              </ul>
            </div>

            {/* 5. Disclaimers */}
            <div>
              <h4 className="text-subtitle mb-3">5. Disclaimers and Limitations</h4>
              <div className="space-y-2">
                <p className="text-body text-gray-600">
                  <strong>Service Availability:</strong> This service is provided &quot;as is&quot; without warranties. We do not guarantee 100% uptime or successful extraction from all websites.
                </p>
                <p className="text-body text-gray-600">
                  <strong>Data Accuracy:</strong> While our AI strives for accuracy, extracted data may contain errors. Always verify critical information.
                </p>
                <p className="text-body text-gray-600">
                  <strong>Legal Compliance:</strong> Users are solely responsible for ensuring their scraping activities comply with applicable laws and website terms.
                </p>
              </div>
            </div>

            {/* 6. User Responsibilities */}
            <div>
              <h4 className="text-subtitle mb-3">6. Your Responsibilities</h4>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li className="text-body text-gray-600">
                  Ensure you have legal rights to scrape target websites
                </li>
                <li className="text-body text-gray-600">
                  Respect website owners&apos; intellectual property rights
                </li>
                <li className="text-body text-gray-600">
                  Use extracted data responsibly and ethically
                </li>
                <li className="text-body text-gray-600">
                  Comply with all applicable laws and regulations
                </li>
              </ul>
            </div>

            {/* 7. Changes to Terms */}
            <div>
              <h4 className="text-subtitle mb-3">7. Changes to Terms</h4>
              <p className="text-body text-gray-600">
                We reserve the right to modify these terms at any time. Continued use of the service after changes constitutes acceptance of the new terms.
              </p>
            </div>

            {/* Contact Information */}
            <div className="p-4 rounded-lg bg-gray-100">
              <h4 className="text-subtitle mb-2">Questions or Concerns?</h4>
              <p className="text-body text-gray-600">
                If you have any questions about these Terms of Service, please contact us through our social media channels or project repository.
              </p>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between py-6 px-6 border-t border-gray-200 bg-white">
          <div className="flex items-center gap-2">
            <Shield className="w-4 h-4 text-green-600" />
            <span className="text-caption text-gray-600">
              Your privacy and legal compliance are important to us
            </span>
          </div>
          <button
            onClick={handleAccept}
            className="btn btn-primary flex items-center gap-2"
          >
            <span>I Agree & Continue</span>
          </button>
        </div>
      </div>
    </div>
  )
}
