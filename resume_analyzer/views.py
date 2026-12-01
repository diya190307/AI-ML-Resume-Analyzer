
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.views.decorators.http import require_POST

from .forms import ResumeUploadForm
from .utils import extract_resume_text
from .models import Resume
from .gemini_ai import analyze_resume_with_ai
from job_recommendation.recommender import analyze_resume
from io import BytesIO
from xml.sax.saxutils import escape

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

# =====================================
# UPLOAD AND ANALYZE RESUME
# =====================================

@login_required
def upload_resume(request):

    if request.method == 'POST':

        form = ResumeUploadForm(request.POST, request.FILES)

        if form.is_valid():

            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()

            try:

                resume_text = extract_resume_text(
                    resume.resume_file.path
                )

                if not resume_text.strip():

                    form.add_error(
                        'resume_file',
                        'No readable text found. Please upload a text-based PDF or DOCX.'
                    )

                    resume.delete()

                    return render(
                        request,
                        'upload_resume.html',
                        {'form': form}
                    )

                # AI/ML Analysis
                result = analyze_resume(resume_text)

                # Gemini AI Review
                ai_review = analyze_resume_with_ai(resume_text)

                # Save analysis data
                resume.extracted_text = resume_text
                resume.skills = result.get('skills', [])
                resume.ats_score = result.get('ats_score', 0)
                resume.recommended_jobs = result.get('recommended_jobs', [])
                resume.ai_review = ai_review

                resume.save()

                # Analysis Result Page
                return render(
                    request,
                    'analysis_result.html',
                    {
                        'resume': resume,
                        'skills': result.get('skills', []),
                        'ats_score': result.get('ats_score', 0),
                        'recommended_jobs': result.get('recommended_jobs', []),
                        'missing_skills': result.get('missing_skills', []),
                        'category_scores': result.get('category_scores', {}),
                        'skill_distribution': result.get('skill_distribution', {}),
                        'improvement_suggestions': result.get('improvement_suggestions', []),
                        'ai_review': resume.ai_review,
                    }
                )

            except Exception as error:

                resume.delete()

                form.add_error(
                    'resume_file',
                    f'Resume processing failed: {error}'
                )

    else:

        form = ResumeUploadForm()

    return render(
        request,
        'upload_resume.html',
        {'form': form}
    )


# =====================================
# RESUME ANALYSIS DASHBOARD
# =====================================

@login_required
def resume_history(request):

    resumes = Resume.objects.filter(
        user=request.user
    ).order_by('-uploaded_at')

    latest_resume = resumes.first()

    if latest_resume:

        result = analyze_resume(
            latest_resume.extracted_text or ''
        )

        context = {
            'resumes': resumes,
            'resume': latest_resume,

            'ats_score': result.get(
                'ats_score', latest_resume.ats_score
            ),

            'skills': result.get(
                'skills', latest_resume.skills or []
            ),

            'missing_skills': result.get(
                'missing_skills', []
            ),

            'category_scores': result.get(
                'category_scores', {}
            ),

            'skill_distribution': result.get(
                'skill_distribution', {}
            ),

            'job_recommendations': result.get(
                'recommended_jobs', []
            ),

            'improvement_suggestions': result.get(
                'improvement_suggestions', []
            ),

            'ai_review': latest_resume.ai_review,
        }

    else:

        context = {
            'resumes': resumes,
            'resume': None,
            'ats_score': 0,
            'skills': [],
            'missing_skills': [],
            'category_scores': {},
            'skill_distribution': {},
            'job_recommendations': [],
            'improvement_suggestions': [],
            'ai_review': None,
        }

    return render(
        request,
        'dashboard.html',
        context
    )


# =====================================
# VIEW PREVIOUS RESUME REVIEW
# =====================================

@login_required
def view_resume_review(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    # Recalculate chart and analysis data
    result = analyze_resume(
        resume.extracted_text or ''
    )

    return render(
        request,
        'analysis_result.html',
        {
            'resume': resume,

            'skills': result.get(
                'skills', resume.skills or []
            ),

            'ats_score': result.get(
                'ats_score', resume.ats_score
            ),

            'recommended_jobs': result.get(
                'recommended_jobs', resume.recommended_jobs or []
            ),

            'missing_skills': result.get(
                'missing_skills', []
            ),

            'category_scores': result.get(
                'category_scores', {}
            ),

            'skill_distribution': result.get(
                'skill_distribution', {}
            ),

            'improvement_suggestions': result.get(
                'improvement_suggestions', []
            ),

            'ai_review': resume.ai_review,
        }
    )


# =====================================
# DOWNLOAD RESUME
# =====================================

@login_required
def download_resume(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    filename = resume.resume_file.name.split('/')[-1]

    return FileResponse(
        resume.resume_file.open('rb'),
        as_attachment=True,
        filename=filename
    )


# =====================================
# DELETE RESUME
# =====================================

@login_required
@require_POST
def delete_resume(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    if resume.resume_file:
        resume.resume_file.delete(save=False)

    resume.delete()

    return redirect('resume_history')

# =====================================
# DOWNLOAD PDF ANALYSIS REPORT
# =====================================

@login_required

@login_required
def download_analysis_pdf(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    result = analyze_resume(resume.extracted_text or '')

    buffer = BytesIO()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="AI_Resume_Report_{resume.id}.pdf"'
    )

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=65,
        bottomMargin=55
    )

    styles = getSampleStyleSheet()

    purple = colors.HexColor('#7047B8')
    light_purple = colors.HexColor('#F1ECFA')
    dark = colors.HexColor('#29243A')
    grey = colors.HexColor('#666666')

    title_style = ParagraphStyle(
        'ReportTitle',
        parent=styles['Title'],
        fontSize=21,
        leading=26,
        textColor=purple,
        alignment=TA_CENTER,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        leading=17,
        textColor=purple,
        spaceBefore=15,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['BodyText'],
        fontSize=9,
        leading=14,
        textColor=dark,
        spaceAfter=5
    )

    small_style = ParagraphStyle(
        'SmallText',
        parent=body_style,
        fontSize=8,
        textColor=grey
    )

    # HEADER AND FOOTER
    def draw_header_footer(canvas, doc):

        canvas.saveState()

        page_width, page_height = A4

        # Header
        canvas.setFillColor(purple)
        canvas.rect(
            0,
            page_height - 12,
            page_width,
            12,
            fill=1,
            stroke=0
        )

        canvas.setFont('Helvetica-Bold', 9)
        canvas.setFillColor(purple)
        canvas.drawString(
            45,
            page_height - 35,
            'AI RESUME ANALYZER'
        )

        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(grey)
        canvas.drawRightString(
            page_width - 45,
            page_height - 35,
            'Resume Analysis Report'
        )

        canvas.setStrokeColor(colors.HexColor('#DDDDDD'))
        canvas.line(
            45,
            page_height - 43,
            page_width - 45,
            page_height - 43
        )

        # Footer
        canvas.setStrokeColor(colors.HexColor('#DDDDDD'))
        canvas.line(45, 38, page_width - 45, 38)

        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(grey)

        canvas.drawString(
            45,
            25,
            'Generated by AI Resume Analyzer'
        )

        canvas.drawRightString(
            page_width - 45,
            25,
            f'Page {doc.page}'
        )

        canvas.restoreState()

    story = []

    # REPORT TITLE
    story.append(Spacer(1, 8))
    story.append(
        Paragraph('AI RESUME ANALYSIS REPORT', title_style)
    )

    story.append(
        Paragraph(
            f'Candidate: {escape(str(request.user.username))}',
            small_style
        )
    )

    story.append(Spacer(1, 15))

    # ATS SCORE SUMMARY
    ats_score = result.get('ats_score', 0)

    score_table = Table(
        [[
            Paragraph(
                f'<b>ATS MATCHING SCORE</b><br/>'
                f'<font size="24" color="#7047B8">'
                f'{escape(str(ats_score))}/100</font>',
                body_style
            ),
            Paragraph(
                '<b>REPORT DETAILS</b><br/>'
                f'Resume ID: {resume.id}<br/>'
                'Analysis: Completed',
                body_style
            )
        ]],
        colWidths=[3.2 * inch, 2.3 * inch]
    )

    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_purple),
        ('BOX', (0, 0), (-1, -1), 0.7, purple),
        ('PADDING', (0, 0), (-1, -1), 12),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(score_table)

    # DETECTED SKILLS
    story.append(
        Paragraph('1. Detected Skills', heading_style)
    )

    skills = result.get('skills', []) or []

    story.append(
        Paragraph(
            escape(', '.join(map(str, skills)))
            if skills else 'No skills detected.',
            body_style
        )
    )

    # MISSING SKILLS
    story.append(
        Paragraph('2. Missing Skills', heading_style)
    )

    missing_skills = result.get('missing_skills', []) or []

    story.append(
        Paragraph(
            escape(', '.join(map(str, missing_skills)))
            if missing_skills else 'No missing skills found.',
            body_style
        )
    )

    # CATEGORY ANALYSIS
    story.append(
        Paragraph('3. Category Analysis', heading_style)
    )

    category_data = [['Category', 'Score']]

    for category, score in (result.get('category_scores', {}) or {}).items():
        category_data.append([
            escape(str(category)),
            f'{escape(str(score))}%'
        ])

    if len(category_data) == 1:
        category_data.append(['No category data available', '-'])

    category_table = Table(
        category_data,
        colWidths=[4 * inch, 1.5 * inch],
        repeatRows=1
    )

    category_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), purple),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDDDDD')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, light_purple]),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(category_table)

    # SKILL DISTRIBUTION
    story.append(
        Paragraph('4. Skill Distribution', heading_style)
    )

    distribution = result.get('skill_distribution', {}) or {}

    distribution_data = [['Category', 'Detected Skills']]

    for category, count in distribution.items():
        distribution_data.append([
            escape(str(category)),
            str(count)
        ])

    if len(distribution_data) == 1:
        distribution_data.append(['No distribution data available', '-'])

    distribution_table = Table(
        distribution_data,
        colWidths=[4 * inch, 1.5 * inch],
        repeatRows=1
    )

    distribution_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), purple),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#DDDDDD')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, light_purple]),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(distribution_table)

    # GEMINI AI REVIEW
    story.append(
        Paragraph('5. Gemini AI Resume Review', heading_style)
    )

    ai_review = resume.ai_review or 'AI review not available.'

    for line in ai_review.splitlines():

        line = line.strip()

        if not line:
            story.append(Spacer(1, 4))
            continue

        # Basic Markdown cleanup
        clean_line = (
            line.replace('**', '')
                .replace('__', '')
                .replace('`', '')
        )

        if clean_line.startswith('#'):
            clean_line = clean_line.lstrip('#').strip()

            story.append(
                Paragraph(
                    escape(clean_line),
                    heading_style
                )
            )

        elif clean_line.startswith(('-', '*')):
            story.append(
                Paragraph(
                    '- ' + escape(clean_line[1:].strip()),
                    body_style
                )
            )

        else:
            story.append(
                Paragraph(
                    escape(clean_line),
                    body_style
                )
            )

    # JOB RECOMMENDATIONS
    story.append(
        Paragraph('6. Recommended Jobs', heading_style)
    )

    recommended_jobs = result.get('recommended_jobs', []) or []

    if not recommended_jobs:
        story.append(
            Paragraph('No job recommendations available.', body_style)
        )

    for job in recommended_jobs:

        job_title = escape(str(job.get('title', 'Recommended Job')))
        description = escape(str(job.get('description', '')))

        job_content = (
            f'<b>{job_title}</b><br/>'
            f'{description}<br/>'
            f'Match Score: {escape(str(job.get("match_score", 0)))}% '
            f'| ATS Match: {escape(str(job.get("ats_score", 0)))}%'
        )

        story.append(
            Paragraph(job_content, body_style)
        )

        story.append(Spacer(1, 8))

    # IMPROVEMENT SUGGESTIONS
    story.append(
        Paragraph('7. Improvement Suggestions', heading_style)
    )

    suggestions = result.get('improvement_suggestions', []) or []

    if not suggestions:
        story.append(
            Paragraph('No improvement suggestions available.', body_style)
        )

    for suggestion in suggestions:
        story.append(
            Paragraph(
                '- ' + escape(str(suggestion)),
                body_style
            )
        )

    # BUILD PDF
    document.build(
        story,
        onFirstPage=draw_header_footer,
        onLaterPages=draw_header_footer
    )

    pdf = buffer.getvalue()
    buffer.close()

    response.write(pdf)

    return response
