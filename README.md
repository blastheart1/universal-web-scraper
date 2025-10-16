# Universal Website Scraper

<div align="center">

![Universal Website Scraper](https://img.shields.io/badge/Universal-Website%20Scraper-blue?style=for-the-badge&logo=web)
![AI-Powered](https://img.shields.io/badge/AI-Powered-green?style=for-the-badge&logo=openai)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-red?style=for-the-badge&logo=fastapi)
![Next.js](https://img.shields.io/badge/Frontend-Next.js-black?style=for-the-badge&logo=next.js)

**An intelligent, AI-powered web scraping platform that adapts to any website structure**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node.js-18+-green.svg)](https://nodejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

## 🌟 Features

- **🤖 AI-Powered Analysis**: Uses OpenAI GPT models for intelligent data extraction
- **🔍 Universal Discovery**: Automatically adapts to any website structure
- **⚡ Real-time Processing**: Live progress updates with Server-Sent Events
- **📊 Multiple Output Formats**: JSON, CSV, and interactive tables
- **🧹 Smart Data Cleaning**: AI-powered cell-level data cleaning
- **🎯 Keyword-Driven**: Extract specific data using targeted keywords
- **🔒 Secure & Private**: No data storage, all processing in real-time
- **📱 Responsive Design**: Modern, Apple-inspired UI that works on all devices

## 🏗️ Architecture

```
universal-website-scraper/
├── backend/                    # FastAPI Python backend
│   ├── main.py                # FastAPI application entry point
│   ├── routers/               # API route handlers
│   │   ├── scrape.py          # Scraping endpoints
│   │   └── cell_cleaner.py    # Cell cleaning endpoints
│   ├── services/              # Core business logic
│   │   ├── discovery_engine.py        # Website crawling & HTML parsing
│   │   ├── maximized_ai_analyzer.py  # AI-powered data extraction
│   │   ├── keyword_enhanced_extractor.py  # Keyword-driven extraction
│   │   ├── fallback_data_cleaner.py  # Python-based data cleaning
│   │   ├── simple_cell_cleaner.py    # Lightweight cell cleaning
│   │   ├── optimized_rate_limiter.py # OpenAI API rate limiting
│   │   └── aggregator.py      # Data aggregation & formatting
│   ├── utils/
│   │   └── schema.py          # Pydantic models
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables (create from env.example)
│
├── frontend/                  # Next.js React frontend
│   ├── app/
│   │   ├── page.tsx           # Main dashboard
│   │   ├── layout.tsx         # Root layout
│   │   └── api/               # API proxy routes
│   │       └── clean-cell/    # Cell cleaning API proxy
│   ├── components/
│   │   ├── InputForm.tsx      # URL & configuration input
│   │   ├── ProgressPanel.tsx  # Real-time job progress
│   │   ├── DataTable.tsx      # Data visualization with cleaning
│   │   ├── CleanDataModal.tsx # Modal for cleaned data
│   │   └── TermsOfServiceModal.tsx # Terms of Service modal
│   ├── hooks/
│   │   └── useScraper.ts      # Scraping logic with SSE
│   ├── styles/
│   │   └── globals.css        # Tailwind CSS with Apple-inspired design
│   ├── package.json           # Node.js dependencies
│   └── next.config.js         # Next.js configuration
│
├── env.example                # Environment variables template
├── docker-compose.yml         # Docker orchestration
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm/yarn
- **OpenAI API Key** (for AI-powered analysis)

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp ../env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your-actual-api-key-here
   API_HOST=0.0.0.0
   API_PORT=8000
   FRONTEND_URL=http://localhost:3000
   ```

5. **Run the backend**:
   ```bash
   python main.py
   ```
   
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory** (in a new terminal):
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment**:
   ```bash
   cp ../env.example .env.local
   ```
   
   Edit `.env.local`:
   ```env
   NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
   ```

4. **Run the frontend**:
   ```bash
   npm run dev
   ```
   
   The frontend will be available at `http://localhost:3000`

### Docker Setup (Alternative)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd universal-website-scraper
   ```

2. **Set up environment**:
   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key
   ```

3. **Run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

## 🔧 Configuration

### Backend Configuration

Edit `backend/.env`:
```env
OPENAI_API_KEY=sk-...           # Your OpenAI API key
API_HOST=0.0.0.0                # API host
API_PORT=8000                   # API port
FRONTEND_URL=http://localhost:3000  # CORS origin
```

### Frontend Configuration

Edit `frontend/.env.local`:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## 📖 Usage

### Web Interface

1. **Open your browser** and navigate to `http://localhost:3000`
2. **Accept the Terms of Service** (first-time users only)
3. **Enter a website URL** you want to scrape
4. **Add keywords** (optional) to specify what data to extract
5. **Select output format**: JSON, CSV, or Table
6. **Adjust crawl depth** (1-5) for larger sites
7. **Click "Start Scraping"** and watch the real-time progress
8. **Clean individual cells** using the AI-powered cell cleaner
9. **Export your data** in your preferred format

### API Usage

#### Start a Scraping Job
```bash
curl -X POST "http://localhost:8000/api/scrape" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "keywords": ["product", "price", "description"],
    "data_format": "json",
    "max_depth": 2
  }'
```

#### Check Job Status
```bash
curl "http://localhost:8000/api/scrape/{job_id}"
```

#### Get Results
```bash
# JSON format
curl "http://localhost:8000/api/results/json"

# CSV format
curl "http://localhost:8000/api/results/csv"
```

#### Clean Individual Cell
```bash
curl -X POST "http://localhost:8000/api/clean-cell" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "messy data to clean",
    "column": "name"
  }'
```

### JavaScript/TypeScript Client

```typescript
// Start scraping
const response = await fetch('http://localhost:8000/api/scrape', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    url: 'https://example.com',
    keywords: ['name', 'address', 'phone'],
    data_format: 'json',
    max_depth: 2
  })
})

const { job_id } = await response.json()

// Poll for completion
const checkStatus = async () => {
  const status = await fetch(`http://localhost:8000/api/scrape/${job_id}`)
  const result = await status.json()
  
  if (result.status === 'completed') {
    const data = await fetch('http://localhost:8000/api/results/json')
    return await data.json()
  }
  
  if (result.status === 'failed') {
    throw new Error(result.error)
  }
  
  // Continue polling
  setTimeout(checkStatus, 2000)
}

checkStatus()
```

### Python API Client

```python
import requests
import time

# Start scraping
response = requests.post('http://localhost:8000/api/scrape', json={
    'url': 'https://example.com',
    'keywords': ['product', 'price'],
    'data_format': 'json',
    'max_depth': 2
})

job_id = response.json()['job_id']

# Poll for completion
while True:
    status = requests.get(f'http://localhost:8000/api/scrape/{job_id}')
    result = status.json()
    print(f"Status: {result['status']} - Progress: {result['progress']}%")
    
    if result['status'] in ['completed', 'failed']:
        break
    time.sleep(2)

# Get results
if result['status'] == 'completed':
    json_results = requests.get('http://localhost:8000/api/results/json')
    print(json_results.json())
```

## 📊 Output Formats

### JSON Format
```json
{
  "format": "json",
  "data": [
    {
      "name": "Business Name",
      "address": "123 Main St",
      "phone": "+1-555-0123",
      "email": "contact@business.com"
    }
  ],
  "total_records": 1,
  "extraction_method": "ai_analysis"
}
```

### CSV Format
```csv
name,address,phone,email
"Business Name","123 Main St","+1-555-0123","contact@business.com"
```

### Table Format
Interactive HTML table with search, sort, and export functionality.

## 🛡️ Security Features

- **🔒 No Data Storage**: All processing happens in real-time, no data persistence
- **🛡️ Environment Variables**: All sensitive configuration via environment variables
- **🔐 API Key Protection**: OpenAI API keys never exposed to frontend
- **🌐 CORS Protection**: Configurable CORS origins for production
- **📝 Terms of Service**: Mandatory ToS acceptance for legal compliance
- **🚫 Rate Limiting**: Built-in OpenAI API rate limiting and quota management
- **🧹 Input Validation**: Comprehensive input sanitization and validation

## 🔧 Advanced Configuration

### Rate Limiting
The system includes intelligent rate limiting for OpenAI API calls:
- **GPT-4o-mini**: 10,000 RPM, 1M TPM
- **GPT-4o**: 5,000 RPM, 200K TPM
- **Automatic fallback** to Python-based cleaning when limits are reached

### Crawl Depth Control
- **Depth 1**: Single page only
- **Depth 2-3**: Moderate site exploration
- **Depth 4-5**: Deep site crawling (use with caution)

### Keyword Optimization
- **Specific keywords**: "name, address, phone" for business listings
- **Product keywords**: "title, price, description" for e-commerce
- **Content keywords**: "headline, content, author" for news sites

## 🐛 Troubleshooting

### Common Issues

1. **"OpenAI API Key not found"**
   - Ensure `OPENAI_API_KEY` is set in `backend/.env`
   - Verify the API key is valid and has sufficient credits

2. **"CORS error"**
   - Check that `FRONTEND_URL` in backend matches your frontend URL
   - Ensure both services are running on correct ports

3. **"Rate limit exceeded"**
   - The system automatically handles rate limits
   - Consider upgrading your OpenAI plan for higher limits

4. **"No data extracted"**
   - Try different keywords
   - Increase crawl depth
   - Check if the website blocks scraping

### Debug Mode

Enable debug logging:
```bash
# Backend
export LOG_LEVEL=DEBUG
python main.py

# Frontend
npm run dev
```

## 🤝 Contributing

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit your changes**: `git commit -m 'Add amazing feature'`
4. **Push to the branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### Development Setup

```bash
# Backend development
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python main.py

# Frontend development
cd frontend
npm install
npm run dev
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI** for providing the GPT models that power the AI analysis
- **FastAPI** for the excellent Python web framework
- **Next.js** for the React framework
- **Tailwind CSS** for the utility-first CSS framework
- **BeautifulSoup** for HTML parsing capabilities

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/universal-website-scraper/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/universal-website-scraper/discussions)
- **Email**: [your-email@example.com](mailto:your-email@example.com)

---

<div align="center">

**Built with ❤️ for the open source community**

[⭐ Star this repo](https://github.com/your-username/universal-website-scraper) | [🐛 Report Bug](https://github.com/your-username/universal-website-scraper/issues) | [💡 Request Feature](https://github.com/your-username/universal-website-scraper/issues)

</div>