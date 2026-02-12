import os
import io
from pypdf import PdfWriter
import google.generativeai as genai
from django.shortcuts import render, get_object_or_404, redirect
from .forms import StudyMaterialForm
from .models import StudySession
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit

# Configuration
genai.configure(api_key=os.getenv("GEMINI_API_KEY"), transport='rest')

# --- Helper Functions ---

def merge_pdfs(file_list):
    """Merges multiple PDF files into one in-memory object"""
    merger = PdfWriter()
    for f in file_list:
        merger.append(f)
    
    output = io.BytesIO()
    merger.write(output)
    output.seek(0)
    return output

# --- Primary Views ---
def landing_page(request):
    """Initial landing page for the website"""
    return render(request, 'study_engine/landing_page.html')
    model = genai.GenerativeModel('gemini-2.5-flash-lite')


def upload_and_process(request):
    """Main view to handle file uploads and Gemini AI processing"""
    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            session = StudySession.objects.create(unit_name=form.cleaned_data['unit_name'])
            
            try:
                # 1. Merge the PDFs in memory
                master_outline = merge_pdfs(request.FILES.getlist('outlines'))
                master_lectures = merge_pdfs(request.FILES.getlist('lectures'))

                # 2. Upload to Gemini File API
                g_outline = genai.upload_file(
                    master_outline, 
                    mime_type="application/pdf",
                    display_name=f"{session.unit_name}_outline.pdf"
                )
                g_lectures = genai.upload_file(
                    master_lectures, 
                    mime_type="application/pdf",
                    display_name=f"{session.unit_name}_notes.pdf"
                )

                # 3. Generate Summary using the stable Flash model (Higher Quota)
                model = genai.GenerativeModel('gemini-2.5-flash-lite')
                
                prompt = (
                    f"You are an expert academic tutor for the unit: {session.unit_name}. "
                    "I have provided two master files: 'Master Outline' and 'Master Lecture Notes'.\n\n"
                    "INSTRUCTIONS:\n"
                    "1. If the 'Master Outline' contains Exam Questions/Past Papers: "
                    "Answer every question found in the past paper using ONLY information from the 'Master Lecture Notes'. "
                    "If an answer is not in the notes, state 'Information not found in provided lectures'.\n\n"
                    "2. If the 'Master Outline' is a Syllabus/Course Outline: "
                    "For every topic or learning objective listed, extract the essential study content from the 'Master Lecture Notes'. "
                    "Exclude all filler, introductory fluff, or details not mentioned in the outline.\n\n"
                    "3. OUTPUT FORMAT:\n"
                    "Use clear headings, bullet points for key facts, and bold important terms. "
                    "The goal is for the student to only read what is 100% relevant for their exam."
                )

                response = model.generate_content([g_outline, g_lectures, prompt])
                
                session.processed_summary = response.text
                session.save()

                return render(request, 'study_engine/result.html', {
                    'unit_name': session.unit_name,
                    'summary': session.processed_summary,
                    'session': session
                })

            except Exception as e:
                return render(request, 'study_engine/upload.html', {
                    'form': form, 
                    'error': f"Processing Error: {str(e)}"
                })
    else:
        form = StudyMaterialForm()
    return render(request, 'study_engine/upload.html', {'form': form})

def dashboard(request):
    """View to show history of all study sessions"""
    sessions = StudySession.objects.all().order_by('-created_at')
    return render(request, 'study_engine/dashboard.html', {'sessions': sessions})

def result_view(request, session_id):
    """View to revisit a specific past study guide"""
    session = get_object_or_404(StudySession, id=session_id)
    return render(request, 'study_engine/result.html', {
        'unit_name': session.unit_name,
        'summary': session.processed_summary,
        'session': session
    })

def about(request):
    """Static page explaining the Smart Filter logic"""
    return render(request, 'study_engine/about.html')

def delete_session(request, session_id):
    session = get_object_or_404(StudySession, id=session_id)
    if request.method == 'POST':
        session.delete()
    return redirect('dashboard')

# --- Export Views ---

def download_summary_pdf(request, session_id):
    """Generates a professional PDF version of the AI summary"""
    session = get_object_or_404(StudySession, id=session_id)
    summary_text = session.processed_summary

    response = HttpResponse(content_type='application/pdf')
    filename = f"{session.unit_name}_Study_Guide.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    response['X-Content-Type-Options'] = 'nosniff'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter
    
    # Header Styling
    p.setFont("Helvetica-Bold", 18)
    p.setFillColorRGB(0.1, 0.3, 0.6)
    p.drawString(70, height - 50, f"EXAM PREP: {session.unit_name}")
    
    p.setFont("Helvetica", 10)
    p.setFillColorRGB(0.4, 0.4, 0.4)
    p.drawString(70, height - 65, f"Source: {session.unit_name} Lecture Notes")
    p.drawString(70, height - 78, f"Filtered by: Course Outline / Past Papers")
    p.line(70, height - 85, 540, height - 85)

    # Content Settings
    p.setFillColorRGB(0, 0, 0)
    y = height - 110
    margin = 70
    max_width = 470
    line_height = 16

    raw_lines = summary_text.split('\n')
    for raw_line in raw_lines:
        if not raw_line.strip():
            y -= 10
            continue
            
        is_bold = False
        display_line = raw_line.replace('**', '')
        
        if raw_line.strip().startswith('**') or raw_line.strip().startswith('#'):
            p.setFont("Helvetica-Bold", 12)
            is_bold = True
        else:
            p.setFont("Helvetica", 11)

        wrapped_lines = simpleSplit(display_line, p._fontname, p._fontsize, max_width)
        for line in wrapped_lines:
            if y < 60:
                p.showPage()
                y = height - 70
                p.setFont("Helvetica-Bold" if is_bold else "Helvetica", 12 if is_bold else 11)
            p.drawString(margin, y, line)
            y -= line_height

    p.showPage()
    p.save()
    return response