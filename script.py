
# Create a quick and simple Streamlit app for resume screening
streamlit_app_code = '''import streamlit as st
import PyPDF2
import docx
import io
import zipfile
import json
from datetime import datetime
import pandas as pd
import re
import openai

# Page configuration
st.set_page_config(
    page_title="Resume Screening Tool - Revent CTO",
    page_icon="📄",
    layout="wide"
)

# Initialize session state
if 'processed_resumes' not in st.session_state:
    st.session_state.processed_resumes = []

# Scoring criteria based on your JD
SCORING_CRITERIA = {
    "Core Technical Proficiency": {
        "weight": 40,
        "keywords": ["react", "node", "python", "django", "aws", "gcp", "azure", "microservices", 
                    "docker", "kubernetes", "ai", "ml", "llm", "gpt", "machine learning", "devops", "ci/cd"]
    },
    "Product & Startup Execution": {
        "weight": 25,
        "keywords": ["mvp", "product", "startup", "0-to-1", "shipped", "launched", "prototype", 
                    "agile", "founded", "co-founder"]
    },
    "Leadership & Cultural Fit": {
        "weight": 20,
        "keywords": ["led team", "managed", "mentored", "hired", "leadership", "founder", 
                    "entrepreneurial", "ownership"]
    },
    "Domain Alignment": {
        "weight": 10,
        "keywords": ["e-commerce", "saas", "subscription", "fintech", "supply chain", 
                    "b2b", "sustainability"]
    },
    "Innovation Mindset": {
        "weight": 5,
        "keywords": ["github", "open source", "hackathon", "langchain", "vector db", 
                    "experimenting", "blog", "conference"]
    }
}

def extract_text_from_pdf(file):
    """Extract text from PDF file"""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_text_from_docx(file):
    """Extract text from DOCX file"""
    try:
        doc = docx.Document(io.BytesIO(file.read()))
        text = "\\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"

def extract_contact_info(text):
    """Extract basic contact information from resume"""
    info = {
        "email": "",
        "phone": "",
        "linkedin": "",
        "github": ""
    }
    
    # Email
    email_pattern = r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}\\b'
    emails = re.findall(email_pattern, text)
    info["email"] = emails[0] if emails else "Not found"
    
    # Phone
    phone_pattern = r'[\\+]?[(]?[0-9]{1,4}[)]?[-\\s\\.]?[(]?[0-9]{1,4}[)]?[-\\s\\.]?[0-9]{1,4}[-\\s\\.]?[0-9]{1,9}'
    phones = re.findall(phone_pattern, text)
    info["phone"] = phones[0] if phones else "Not found"
    
    # LinkedIn
    linkedin_pattern = r'linkedin\\.com/in/[\\w-]+'
    linkedin = re.search(linkedin_pattern, text, re.IGNORECASE)
    info["linkedin"] = linkedin.group(0) if linkedin else "Not found"
    
    # GitHub
    github_pattern = r'github\\.com/[\\w-]+'
    github = re.search(github_pattern, text, re.IGNORECASE)
    info["github"] = github.group(0) if github else "Not found"
    
    return info

def calculate_keyword_score(text, category_data):
    """Calculate score based on keyword matching"""
    text_lower = text.lower()
    keywords = category_data["keywords"]
    
    # Count keyword matches
    matches = sum(1 for keyword in keywords if keyword in text_lower)
    
    # Calculate percentage score
    max_score = category_data["weight"]
    score = min(max_score, (matches / len(keywords)) * max_score * 1.5)
    
    return round(score, 2)

def score_resume_simple(text):
    """Simple keyword-based scoring (no API needed for demo)"""
    scores = {}
    
    for category, data in SCORING_CRITERIA.items():
        scores[category] = calculate_keyword_score(text, data)
    
    total_score = sum(scores.values())
    
    # Determine status
    if total_score >= 80:
        status = "Top Priority"
    elif total_score >= 70:
        status = "High Priority"
    elif total_score >= 60:
        status = "Consider"
    else:
        status = "Not Shortlisted"
    
    return {
        "scores": scores,
        "total_score": round(total_score, 2),
        "status": status
    }

def score_resume_with_ai(text, api_key):
    """AI-powered scoring using OpenAI (requires API key)"""
    try:
        openai.api_key = api_key
        
        prompt = f"""Analyze this resume for a CTO (Co-Founder Track) position and score it on these criteria:

1. Core Technical Proficiency (40 points): Full-stack development, system architecture, AI/ML, DevOps
2. Product & Startup Execution (25 points): MVP delivery, product ownership, hands-on coding
3. Leadership & Cultural Fit (20 points): Team building, entrepreneurial mindset, grit
4. Domain Alignment (10 points): E-commerce, SaaS, supply chain, fintech experience
5. Innovation Mindset (5 points): Emerging tech, community involvement

Resume text:
{text[:3000]}

Provide scores in JSON format:
{{"technical": X, "product": X, "leadership": X, "domain": X, "innovation": X, "total": X, "status": "Top Priority/High Priority/Consider/Not Shortlisted", "summary": "brief summary"}}"""

        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        st.warning(f"AI scoring failed: {str(e)}. Using keyword-based scoring instead.")
        return score_resume_simple(text)

def process_resume(file, filename, use_ai=False, api_key=None):
    """Process a single resume file"""
    # Extract text
    if filename.endswith('.pdf'):
        text = extract_text_from_pdf(file)
    elif filename.endswith('.docx'):
        text = extract_text_from_docx(file)
    else:
        return None
    
    # Extract contact info
    contact_info = extract_contact_info(text)
    
    # Score resume
    if use_ai and api_key:
        score_result = score_resume_with_ai(text, api_key)
    else:
        score_result = score_resume_simple(text)
    
    # Combine results
    result = {
        "filename": filename,
        "name": filename.replace('.pdf', '').replace('.docx', '').replace('_', ' ').title(),
        "email": contact_info["email"],
        "phone": contact_info["phone"],
        "linkedin": contact_info["linkedin"],
        "github": contact_info["github"],
        "total_score": score_result["total_score"],
        "status": score_result["status"],
        "processed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    if "scores" in score_result:
        result.update(score_result["scores"])
    else:
        result["technical"] = score_result.get("technical", 0)
        result["product"] = score_result.get("product", 0)
        result["leadership"] = score_result.get("leadership", 0)
        result["domain"] = score_result.get("domain", 0)
        result["innovation"] = score_result.get("innovation", 0)
    
    return result

# Main app
st.title("📄 AI Resume Screening Tool")
st.subheader("CTO (Co-Founder Track) - Revent")

st.markdown("---")

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    use_ai = st.checkbox("Use AI Scoring (OpenAI)", value=False)
    
    if use_ai:
        api_key = st.text_input("OpenAI API Key", type="password", help="Required for AI-powered scoring")
    else:
        api_key = None
        st.info("Using keyword-based scoring (faster, no API key needed)")
    
    st.markdown("---")
    st.markdown("### Scoring Breakdown")
    st.markdown("- **Technical**: 40 points")
    st.markdown("- **Product**: 25 points")
    st.markdown("- **Leadership**: 20 points")
    st.markdown("- **Domain**: 10 points")
    st.markdown("- **Innovation**: 5 points")

# File upload section
st.header("📤 Upload Resumes")

upload_type = st.radio("Upload Method", ["Individual Files", "ZIP File"])

if upload_type == "Individual Files":
    uploaded_files = st.file_uploader(
        "Upload PDF or DOCX files",
        type=['pdf', 'docx'],
        accept_multiple_files=True
    )
    
    if uploaded_files and st.button("Process Resumes", type="primary"):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, file in enumerate(uploaded_files):
            status_text.text(f"Processing {file.name}...")
            result = process_resume(file, file.name, use_ai, api_key)
            
            if result:
                st.session_state.processed_resumes.append(result)
            
            progress_bar.progress((idx + 1) / len(uploaded_files))
        
        status_text.text("✅ Processing complete!")
        st.success(f"Processed {len(uploaded_files)} resumes successfully!")

else:
    zip_file = st.file_uploader("Upload ZIP file containing resumes", type=['zip'])
    
    if zip_file and st.button("Process ZIP File", type="primary"):
        with zipfile.ZipFile(io.BytesIO(zip_file.read())) as zf:
            resume_files = [f for f in zf.namelist() if f.endswith(('.pdf', '.docx'))]
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for idx, filename in enumerate(resume_files):
                status_text.text(f"Processing {filename}...")
                
                with zf.open(filename) as file:
                    file_obj = io.BytesIO(file.read())
                    result = process_resume(file_obj, filename, use_ai, api_key)
                    
                    if result:
                        st.session_state.processed_resumes.append(result)
                
                progress_bar.progress((idx + 1) / len(resume_files))
            
            status_text.text("✅ Processing complete!")
            st.success(f"Processed {len(resume_files)} resumes from ZIP file!")

# Display results
if st.session_state.processed_resumes:
    st.markdown("---")
    st.header("📊 Results Dashboard")
    
    df = pd.DataFrame(st.session_state.processed_resumes)
    
    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Processed", len(df))
    with col2:
        top_priority = len(df[df['status'] == 'Top Priority'])
        st.metric("Top Priority", top_priority)
    with col3:
        high_priority = len(df[df['status'] == 'High Priority'])
        st.metric("High Priority", high_priority)
    with col4:
        avg_score = df['total_score'].mean()
        st.metric("Avg Score", f"{avg_score:.1f}")
    
    st.markdown("---")
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        status_filter = st.multiselect(
            "Filter by Status",
            options=df['status'].unique(),
            default=df['status'].unique()
        )
    with col2:
        min_score = st.slider("Minimum Score", 0, 100, 0)
    
    # Apply filters
    filtered_df = df[
        (df['status'].isin(status_filter)) &
        (df['total_score'] >= min_score)
    ]
    
    # Sort by score
    filtered_df = filtered_df.sort_values('total_score', ascending=False).reset_index(drop=True)
    filtered_df.index = filtered_df.index + 1
    
    # Display table
    st.dataframe(
        filtered_df[[
            'name', 'email', 'phone', 'total_score', 'status',
            'linkedin', 'github'
        ]],
        use_container_width=True,
        height=400
    )
    
    # Export functionality
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    with col2:
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Export to CSV",
            data=csv,
            file_name=f"resume_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    # Clear button
    if st.button("🗑️ Clear All Results"):
        st.session_state.processed_resumes = []
        st.rerun()

else:
    st.info("👆 Upload resumes to get started!")

# Footer
st.markdown("---")
st.markdown("**Developed for Revent CTO Hiring** | Powered by AI Resume Screening")
'''

# Save the Streamlit app
with open('resume_screening_app.py', 'w', encoding='utf-8') as f:
    f.write(streamlit_app_code)

print("✅ Streamlit app created: resume_screening_app.py")
