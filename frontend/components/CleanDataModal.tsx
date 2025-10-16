import { useState } from 'react'
import { X, Copy, Download, Check } from 'lucide-react'

interface CleanDataModalProps {
  isOpen: boolean
  onClose: () => void
  originalText: string
  cleanedText: string
  column: string
}

export default function CleanDataModal({ 
  isOpen, 
  onClose, 
  originalText, 
  cleanedText, 
  column 
}: CleanDataModalProps) {
  const [copied, setCopied] = useState(false)

  if (!isOpen) return null

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(cleanedText)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (error) {
      // Failed to copy text - handled gracefully
    }
  }

  const handleDownloadCSV = () => {
    const csvContent = `Column,Original,Cleaned\n"${column}","${originalText.replace(/"/g, '""')}","${cleanedText.replace(/"/g, '""')}"`
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `cleaned-data-${column}-${Date.now()}.csv`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  return (
    <div className="fixed inset-0 flex items-center justify-center z-50" style={{ backgroundColor: 'rgba(0, 0, 0, 0.5)' }}>
      <div className="max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden" style={{
        backgroundColor: 'var(--color-surface)',
        borderRadius: 'var(--radius-xl)',
        boxShadow: 'var(--shadow-xl)'
      }}>
        {/* Header */}
        <div className="flex items-center justify-between p-6" style={{ borderBottom: '1px solid var(--color-border)' }}>
          <h2 className="text-title">
            Cleaned Data - {column}
          </h2>
          <button
            onClick={onClose}
            className="transition-colors"
            style={{ color: 'var(--color-text-tertiary)' }}
            onMouseEnter={(e) => {
              e.currentTarget.style.color = 'var(--color-text-secondary)'
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.color = 'var(--color-text-tertiary)'
            }}
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-140px)]">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Original Text */}
            <div>
              <h3 className="text-subtitle mb-3">
                Original Text
              </h3>
              <div className="p-4 max-h-60 overflow-y-auto" style={{
                backgroundColor: 'var(--color-border)',
                border: '1px solid var(--color-border)',
                borderRadius: 'var(--radius-lg)'
              }}>
                <pre className="whitespace-pre-wrap text-caption" style={{ color: 'var(--color-text-primary)' }}>
                  {originalText}
                </pre>
              </div>
            </div>

            {/* Cleaned Text */}
            <div>
              <h3 className="text-subtitle mb-3">
                Cleaned Text
              </h3>
              <div className="p-4 max-h-60 overflow-y-auto" style={{
                backgroundColor: '#f0fdf4',
                border: '1px solid #bbf7d0',
                borderRadius: 'var(--radius-lg)'
              }}>
                {cleanedText.includes('|') && cleanedText.includes('---') ? (
                  // Render as markdown table
                  <div className="overflow-x-auto">
                    <table className="min-w-full text-sm">
                      <tbody>
                        {cleanedText.split('\n').map((line, index) => {
                          if (line.includes('|') && !line.includes('---')) {
                            const cells = line.split('|').filter(cell => cell.trim() !== '');
                            return (
                              <tr key={index} className="border-b border-gray-200">
                                {cells.map((cell, cellIndex) => (
                                  <td key={cellIndex} className="px-3 py-2" style={{ color: 'var(--color-text-primary)' }}>
                                    {cell.trim()}
                                  </td>
                                ))}
                              </tr>
                            );
                          }
                          return null;
                        })}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  // Render as regular text
                  <pre className="whitespace-pre-wrap text-caption" style={{ color: 'var(--color-text-primary)' }}>
                    {cleanedText}
                  </pre>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center justify-between p-6" style={{ 
          borderTop: '1px solid var(--color-border)',
          backgroundColor: 'var(--color-border)'
        }}>
          <div className="text-caption" style={{ color: 'var(--color-text-secondary)' }}>
            Column: <span className="font-medium">{column}</span>
          </div>
          <div className="flex gap-3">
            <button
              onClick={handleCopy}
              className="btn btn-primary flex items-center gap-2"
            >
              {copied ? (
                <>
                  <Check className="w-4 h-4" />
                  <span>Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4" />
                  <span>Copy</span>
                </>
              )}
            </button>
            <button
              onClick={handleDownloadCSV}
              className="btn flex items-center gap-2"
              style={{
                backgroundColor: 'var(--color-success)',
                color: 'white'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#16a34a'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = 'var(--color-success)'
              }}
            >
              <Download className="w-4 h-4" />
              <span>Save as CSV</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
