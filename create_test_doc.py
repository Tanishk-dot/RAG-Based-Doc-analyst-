from docx import Document

# Create a simple document
doc = Document()
doc.add_heading('Acme Technologies Company Overview', 0)

doc.add_paragraph('Acme Technologies is a leading provider of enterprise software solutions.')
doc.add_paragraph('Founded in 2010, we specialize in cloud computing and AI-driven technologies.')
doc.add_paragraph('Our mission is to help businesses transform their operations through innovative technology.')

doc.add_heading('Services', level=1)
doc.add_paragraph('Cloud Infrastructure - Enterprise cloud hosting and management')
doc.add_paragraph('Machine Learning Solutions - AI-powered predictive analytics')
doc.add_paragraph('Data Analytics Platform - Real-time business intelligence')

doc.add_heading('About Acme', level=1)
doc.add_paragraph('Acme Technologies was founded to revolutionize how enterprises use data.')
doc.add_paragraph('With over 500 enterprise clients worldwide, we continue to innovate.')

# Save
doc.save('test_document.docx')
print("Document created: test_document.docx")
