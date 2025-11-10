
# Create requirements.txt for the Streamlit app
requirements_content = """streamlit>=1.28.0
PyPDF2>=3.0.0
python-docx>=1.1.0
pandas>=2.0.0
openai>=1.0.0
"""

with open('requirements.txt', 'w') as f:
    f.write(requirements_content)

print("✅ requirements.txt created")
print("\nContents:")
print(requirements_content)
