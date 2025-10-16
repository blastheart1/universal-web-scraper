'use client'

import { useState } from 'react'
import { Search, Plus, X } from 'lucide-react'

interface InputFormProps {
  onSubmit: (data: FormData) => void
  isLoading: boolean
}

export interface FormData {
  url: string
  keywords: string[]
  dataFormat: string
  maxDepth: number
}

export default function InputForm({ onSubmit, isLoading }: InputFormProps) {
  const [url, setUrl] = useState('')
  const [keywords, setKeywords] = useState<string[]>([])
  const [keywordInput, setKeywordInput] = useState('')
  const [dataFormat, setDataFormat] = useState('json')
  const [maxDepth, setMaxDepth] = useState(2)
  const [showSuggestions, setShowSuggestions] = useState(false)

  // Common keyword suggestions
  const keywordSuggestions = [
    'name', 'address', 'phone', 'email', 'website', 'hours', 'services',
    'price', 'description', 'location', 'contact', 'title', 'date',
    'category', 'rating', 'reviews', 'availability', 'features'
  ]

  const handleAddKeyword = () => {
    if (keywordInput.trim() && !keywords.includes(keywordInput.trim())) {
      setKeywords([...keywords, keywordInput.trim()])
      setKeywordInput('')
    }
  }

  const handleKeywordInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setKeywordInput(value)
    
    // Auto-add keyword when comma + space is typed (more natural)
    if (value.includes(', ')) {
      const parts = value.split(', ')
      const newKeyword = parts[0].trim()
      const remaining = parts.slice(1).join(', ').trim()
      
      if (newKeyword && !keywords.includes(newKeyword)) {
        setKeywords([...keywords, newKeyword])
      }
      setKeywordInput(remaining)
    }
  }

  const handleKeywordInputKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    // Handle Enter key to add current input as keyword
    if (e.key === 'Enter') {
      e.preventDefault()
      handleAddKeyword()
    }
    
    // Handle Backspace to remove last keyword if input is empty
    if (e.key === 'Backspace' && keywordInput === '' && keywords.length > 0) {
      setKeywords(keywords.slice(0, -1))
    }
  }

  const handleRemoveKeyword = (keyword: string) => {
    setKeywords(keywords.filter(k => k !== keyword))
  }

  const handleSuggestionClick = (suggestion: string) => {
    if (!keywords.includes(suggestion)) {
      setKeywords([...keywords, suggestion])
    }
    setShowSuggestions(false)
  }

  const handleKeywordInputFocus = () => {
    setShowSuggestions(true)
  }

  const handleKeywordInputBlur = () => {
    // Delay hiding suggestions to allow clicking on them
    setTimeout(() => setShowSuggestions(false), 200)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit({
      url,
      keywords,
      dataFormat,
      maxDepth
    })
  }

  return (
    <div className="card">
      <h2 className="text-title mb-6">Configure Scraping Job</h2>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* URL Input */}
        <div>
          <label htmlFor="url" className="block text-caption font-medium mb-2">
            Target URL *
          </label>
          <div className="relative">
            <input
              type="url"
              id="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://example.com"
              className="input pl-10"
              required
              disabled={isLoading}
            />
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5" style={{ color: 'var(--color-text-tertiary)' }} />
          </div>
        </div>

        {/* Keywords Input */}
        <div>
          <label htmlFor="keywords" className="block text-caption font-medium mb-2">
            Keywords (Optional)
          </label>
          <div className="relative">
            <div className="flex gap-2">
              <input
                type="text"
                id="keywords"
                value={keywordInput}
                onChange={handleKeywordInputChange}
                onKeyDown={handleKeywordInputKeyDown}
                onFocus={handleKeywordInputFocus}
                onBlur={handleKeywordInputBlur}
                placeholder="Type keywords separated by comma + space (e.g., name, address, phone)"
                className="input flex-1"
                disabled={isLoading}
              />
              <button
                type="button"
                onClick={handleAddKeyword}
                className="btn btn-secondary flex items-center gap-2"
                disabled={isLoading}
              >
                <Plus className="w-4 h-4" />
                <span>Add</span>
              </button>
            </div>
            
            {/* Keyword Suggestions */}
            {showSuggestions && (
              <div 
                className="absolute top-full left-0 right-0 mt-1 z-10 max-h-48 overflow-y-auto"
                role="listbox"
                aria-label="Keyword suggestions"
                style={{
                  backgroundColor: 'var(--color-surface)',
                  border: '1px solid var(--color-border)',
                  borderRadius: 'var(--radius-lg)',
                  boxShadow: 'var(--shadow-lg)'
                }}
              >
                <div className="p-2">
                  <div className="text-small mb-2 font-medium">Common Keywords:</div>
                  <div className="flex flex-wrap gap-1">
                    {keywordSuggestions
                      .filter(suggestion => !keywords.includes(suggestion))
                      .map((suggestion) => (
                        <button
                          key={suggestion}
                          type="button"
                          onClick={() => handleSuggestionClick(suggestion)}
                          className="px-2 py-1 text-small rounded transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500"
                          style={{
                            backgroundColor: 'var(--color-border)',
                            color: 'var(--color-text-primary)'
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.backgroundColor = 'var(--color-text-secondary)'
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.backgroundColor = 'var(--color-border)'
                          }}
                          aria-label={`Add keyword: ${suggestion}`}
                        >
                          {suggestion}
                        </button>
                      ))
                    }
                  </div>
                </div>
              </div>
            )}
          </div>
          
          {/* Keywords Tags */}
          {keywords.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-3">
              {keywords.map((keyword) => (
                <span
                  key={keyword}
                  className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-caption transition-all duration-200"
                  style={{
                    backgroundColor: 'var(--color-accent)',
                    color: 'white'
                  }}
                >
                  <span>{keyword}</span>
                  <button
                    type="button"
                    onClick={() => handleRemoveKeyword(keyword)}
                    className="rounded-full p-0.5 transition-colors duration-200 hover:bg-white/20 focus:outline-none focus:ring-2 focus:ring-white/50"
                    disabled={isLoading}
                    aria-label={`Remove keyword: ${keyword}`}
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
          )}
          
          {/* Helper text */}
          <p className="text-small mt-2" style={{ color: 'var(--color-text-secondary)' }}>
            💡 Tip: Type keywords separated by commas, or press Enter to add the current word
          </p>
        </div>

        {/* Data Format Selection */}
        <div>
          <label htmlFor="dataFormat" className="block text-caption font-medium mb-2">
            Output Format
          </label>
          <select
            id="dataFormat"
            value={dataFormat}
            onChange={(e) => setDataFormat(e.target.value)}
            className="input"
            disabled={isLoading}
          >
            <option value="json">JSON</option>
            <option value="csv">CSV</option>
            <option value="table">Table</option>
          </select>
        </div>

        {/* Max Depth Slider */}
        <div>
          <label htmlFor="maxDepth" className="block text-caption font-medium mb-2">
            Crawl Depth: {maxDepth}
          </label>
          <input
            type="range"
            id="maxDepth"
            min="1"
            max="5"
            value={maxDepth}
            onChange={(e) => setMaxDepth(parseInt(e.target.value))}
            className="w-full h-2 rounded-lg appearance-none cursor-pointer"
            style={{
              backgroundColor: 'var(--color-border)',
              borderRadius: 'var(--radius-lg)'
            }}
            disabled={isLoading}
          />
          <div className="flex justify-between text-small mt-1" style={{ color: 'var(--color-text-tertiary)' }}>
            <span>Shallow (1)</span>
            <span>Deep (5)</span>
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isLoading || !url}
          className="w-full btn btn-primary btn-lg flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
              <span>Processing...</span>
            </>
          ) : (
            <>
              <Search className="w-5 h-5" />
              <span>Start Scraping</span>
            </>
          )}
        </button>
      </form>
    </div>
  )
}

