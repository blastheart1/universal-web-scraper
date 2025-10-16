"""
Automated Health Check Script
Verifies all dependencies and configurations are correct
"""
import sys
import subprocess
import os
from pathlib import Path

def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def check_python_version():
    print("\n📋 Checking Python Version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 11:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} (Required: 3.11+)")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (Required: 3.11+)")
        return False

def check_node_version():
    print("\n📋 Checking Node.js Version...")
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        version = result.stdout.strip()
        major = int(version.replace('v', '').split('.')[0])
        if major >= 18:
            print(f"✅ Node.js {version} (Required: v18+)")
            return True
        else:
            print(f"❌ Node.js {version} (Required: v18+)")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found. Please install Node.js 18+")
        return False

def check_backend_dependencies():
    print("\n📋 Checking Backend Dependencies...")
    
    # Check if venv exists
    venv_path = Path("backend/venv")
    if not venv_path.exists():
        print("⚠️  Virtual environment not found. Run: cd backend && python -m venv venv")
        return False
    
    # Check requirements.txt
    requirements_path = Path("backend/requirements.txt")
    if not requirements_path.exists():
        print("❌ requirements.txt not found")
        return False
    
    print("✅ backend/requirements.txt found")
    
    # Check critical files
    critical_files = [
        "backend/main.py",
        "backend/routers/scrape.py",
        "backend/services/discovery_engine.py",
        "backend/services/ai_analyzer.py",
        "backend/services/executor.py",
        "backend/services/aggregator.py",
    ]
    
    all_exist = True
    for file in critical_files:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} missing")
            all_exist = False
    
    return all_exist

def check_backend_env():
    print("\n📋 Checking Backend Environment Variables...")
    env_path = Path("backend/.env")
    
    if not env_path.exists():
        print("❌ backend/.env not found")
        print("   Create it with:")
        print("   OPENAI_API_KEY=your-key-here")
        print("   API_HOST=0.0.0.0")
        print("   API_PORT=8000")
        print("   FRONTEND_URL=http://localhost:3000")
        return False
    
    # Read and check for required variables
    with open(env_path, 'r') as f:
        content = f.read()
    
    required_vars = ['OPENAI_API_KEY', 'FRONTEND_URL']
    missing = []
    
    for var in required_vars:
        if var in content:
            # Check if it has a value
            for line in content.split('\n'):
                if line.startswith(var):
                    if '=' in line and len(line.split('=')[1].strip()) > 0:
                        print(f"✅ {var} is set")
                    else:
                        print(f"⚠️  {var} is empty")
                        missing.append(var)
                    break
        else:
            print(f"❌ {var} not found in .env")
            missing.append(var)
    
    return len(missing) == 0

def check_frontend_dependencies():
    print("\n📋 Checking Frontend Dependencies...")
    
    # Check package.json
    package_path = Path("frontend/package.json")
    if not package_path.exists():
        print("❌ frontend/package.json not found")
        return False
    
    print("✅ frontend/package.json found")
    
    # Check critical files
    critical_files = [
        "frontend/app/page.tsx",
        "frontend/components/InputForm.tsx",
        "frontend/components/ProgressPanel.tsx",
        "frontend/components/DataTable.tsx",
        "frontend/hooks/useScraper.ts",
    ]
    
    all_exist = True
    for file in critical_files:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            print(f"❌ {file} missing")
            all_exist = False
    
    return all_exist

def check_frontend_env():
    print("\n📋 Checking Frontend Environment Variables...")
    env_path = Path("frontend/.env.local")
    
    if not env_path.exists():
        print("⚠️  frontend/.env.local not found (will use defaults)")
        print("   Recommended: Create with NEXT_PUBLIC_API_BASE_URL=http://localhost:8000")
        return True  # Not critical, has defaults
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    if 'NEXT_PUBLIC_API_BASE_URL' in content:
        print("✅ NEXT_PUBLIC_API_BASE_URL is set")
        return True
    else:
        print("⚠️  NEXT_PUBLIC_API_BASE_URL not found (will use default)")
        return True

def check_ports():
    print("\n📋 Checking Port Availability...")
    import socket
    
    ports_to_check = {
        8000: "Backend (FastAPI)",
        3000: "Frontend (Next.js)"
    }
    
    all_available = True
    for port, service in ports_to_check.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            print(f"⚠️  Port {port} ({service}) is in use")
            print(f"   If server is already running, this is expected")
            all_available = False
        else:
            print(f"✅ Port {port} ({service}) is available")
    
    return True  # Not critical

def check_playwright():
    print("\n📋 Checking Playwright Installation...")
    try:
        result = subprocess.run(['playwright', '--version'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print(f"✅ Playwright installed: {result.stdout.strip()}")
            return True
        else:
            print("⚠️  Playwright not found. Install with: playwright install")
            return False
    except:
        print("⚠️  Playwright not found. Install with: playwright install")
        return False

def main():
    print_header("🏥 UNIVERSAL WEBSITE SCRAPER - HEALTH CHECK")
    
    checks = [
        ("Python Version", check_python_version),
        ("Node.js Version", check_node_version),
        ("Backend Dependencies", check_backend_dependencies),
        ("Backend Environment", check_backend_env),
        ("Frontend Dependencies", check_frontend_dependencies),
        ("Frontend Environment", check_frontend_env),
        ("Port Availability", check_ports),
        ("Playwright (Optional)", check_playwright),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Error checking {name}: {str(e)}")
            results.append((name, False))
    
    # Summary
    print_header("📊 HEALTH CHECK SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n📈 Score: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! System is ready to run.")
        print("\nNext steps:")
        print("1. Run: START_BACKEND.bat (or cd backend && python main.py)")
        print("2. Run: START_FRONTEND.bat (or cd frontend && npm run dev)")
        print("3. Run: python test_system.py")
    elif passed >= total - 2:
        print("\n⚠️  Most checks passed. Review warnings above.")
        print("   System may work but some features might be limited.")
    else:
        print("\n❌ Several checks failed. Please fix the issues above.")
        print("   Refer to SETUP.md for detailed setup instructions.")
    
    print("\n" + "=" * 70)
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

