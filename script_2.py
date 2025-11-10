
# Create a README with deployment instructions
readme_content = """# Resume Screening Tool - Quick Deploy Guide

## What This Is
A Streamlit web app that processes 600+ resumes, scores them based on your CTO criteria, and displays results in a dashboard.

## Features
- ✅ Upload individual PDFs/DOCX or bulk ZIP files
- ✅ Automatic contact extraction (email, phone, LinkedIn, GitHub)
- ✅ Keyword-based scoring (instant, no API needed)
- ✅ Optional AI scoring with OpenAI (more accurate)
- ✅ Interactive dashboard with filtering
- ✅ Export results to CSV

## Quick Deploy (5 minutes)

### Option 1: Streamlit Cloud (FREE, Easiest)

1. **Create GitHub repository**
   - Go to github.com and create a new repo
   - Upload these files:
     - resume_screening_app.py
     - requirements.txt

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io/
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `resume_screening_app.py`
   - Click "Deploy"
   
3. **Done!** Your app will be live at: `https://[your-app-name].streamlit.app`

### Option 2: Run Locally (Immediate)

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   streamlit run resume_screening_app.py
   ```

3. Open browser at: `http://localhost:8501`

## How to Use

### Basic Mode (No API Key Needed)
- Just upload resumes
- Uses keyword matching for instant scoring
- Good for quick screening

### AI Mode (More Accurate)
- Get OpenAI API key from: https://platform.openai.com/api-keys
- Toggle "Use AI Scoring" in sidebar
- Enter your API key
- ~$0.50-1 per resume (600 resumes = ~$300-600)

## Scoring Criteria

The tool scores based on your JD requirements:
- **Technical Proficiency** (40%): React, Node, Python, AWS, AI/ML, DevOps
- **Product Execution** (25%): MVP, startup, product delivery
- **Leadership** (20%): Team building, entrepreneurial mindset
- **Domain Alignment** (10%): E-commerce, SaaS, fintech
- **Innovation** (5%): GitHub, open source, emerging tech

## Status Categories
- **Top Priority** (80-100): Interview immediately
- **High Priority** (70-79): Strong candidates
- **Consider** (60-69): Review if needed
- **Not Shortlisted** (<60): Pass

## Export Results
Click "Export to CSV" to download all scored candidates with contact details.

## Troubleshooting

**"Module not found" errors:**
```bash
pip install --upgrade -r requirements.txt
```

**PDF extraction issues:**
Some PDFs (especially scanned) may need OCR. The app will show partial results.

**Slow processing:**
600 resumes takes ~5-10 minutes with keyword scoring, 30-60 minutes with AI scoring.

## Support
For issues, check Streamlit docs: https://docs.streamlit.io/
"""

with open('README.md', 'w') as f:
    f.write(readme_content)

print("✅ README.md created with deployment instructions")
print("\n" + "="*60)
print("FILES READY FOR DEPLOYMENT:")
print("="*60)
print("1. resume_screening_app.py - Main application")
print("2. requirements.txt - Python dependencies")
print("3. README.md - Setup instructions")
print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. Download all 3 files")
print("2. Create GitHub repo and upload them")
print("3. Deploy on Streamlit Cloud (FREE)")
print("4. Your app will be live in 5 minutes!")
print("\nOR run locally with: streamlit run resume_screening_app.py")
