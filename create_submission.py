from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
from PIL import Image

SS_DIR = '/Users/sawanttej/Desktop/HW8/ss'
OUTPUT  = '/Users/sawanttej/Desktop/HW8/HW8_Submission.docx'
MAX_IMG_WIDTH = Inches(6.0)
FONT_NAME = 'Arial'


# ── Helpers ────────────────────────────────────────────────

def set_font(run, size_pt, bold=False, italic=False):
    run.font.name      = FONT_NAME
    run.font.size      = Pt(size_pt)
    run.font.bold      = bold
    run.font.italic    = italic
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_paragraph(doc, text, size_pt=11, bold=False, italic=False,
                  align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size_pt, bold=bold, italic=italic)
    return p


def add_heading(doc, text, size_pt=14, space_before=14, space_after=6):
    add_paragraph(doc, text, size_pt=size_pt, bold=True,
                  space_before=space_before, space_after=space_after)


def add_subheading(doc, text):
    add_paragraph(doc, text, size_pt=12, bold=True,
                  space_before=10, space_after=4)


def add_body(doc, text):
    add_paragraph(doc, text, size_pt=11, space_before=4, space_after=4)


def add_caption(doc, text):
    add_paragraph(doc, text, size_pt=10, italic=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER,
                  space_before=2, space_after=10)


def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_image(doc, filename, caption_text):
    filepath = os.path.join(SS_DIR, filename)
    if not os.path.exists(filepath):
        p = doc.add_paragraph()
        run = p.add_run(f'[Screenshot not found: {filename}]')
        set_font(run, 11, bold=True)
        run.font.color.rgb = RGBColor(180, 0, 0)
        return

    # Get natural dimensions and scale to max width
    with Image.open(filepath) as img:
        w_px, h_px = img.size

    ratio      = MAX_IMG_WIDTH / Inches(w_px / 96)  if w_px > 0 else 1
    img_width  = min(MAX_IMG_WIDTH, Inches(w_px / 96))
    img_height = Inches(h_px / 96) * (img_width / Inches(w_px / 96))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run()
    run.add_picture(filepath, width=img_width)

    add_caption(doc, caption_text)


def add_page_break(doc):
    doc.add_page_break()


def add_workflow_table(doc):
    headers = ['Sender', 'Reads Topic', 'Sends Message', 'To Topic']
    rows = [
        ['You',      '(N/A)',   'A question',    'inbox'],
        ['Planner',  'inbox',   'A TODO plan',   'tasks'],
        ['Writer',   'tasks',   'A draft answer','drafts'],
        ['Reviewer', 'drafts',  'An approval',   'final'],
    ]

    table = doc.add_table(rows=1 + len(rows), cols=4)
    table.style = 'Table Grid'

    # Header row
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        set_font(run, 11, bold=True)

    # Data rows
    for ri, row_data in enumerate(rows):
        for ci, val in enumerate(row_data):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ''
            run = cell.paragraphs[0].add_run(val)
            set_font(run, 11)

    doc.add_paragraph()  # spacing after table


# ── Build Document ─────────────────────────────────────────

doc = Document()

# Set default style
style = doc.styles['Normal']
style.font.name      = FONT_NAME
style.font.size      = Pt(11)
style.font.color.rgb = RGBColor(0, 0, 0)

# Page margins (1 inch all around)
for section in doc.sections:
    section.top_margin    = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin   = Inches(1)
    section.right_margin  = Inches(1)


# ── COVER PAGE ────────────────────────────────────────────
add_paragraph(doc, 'Homework 8 Submission',
              size_pt=20, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER,
              space_before=60, space_after=20)

add_paragraph(doc, 'Name: Tejas Nandkishor Sawant', size_pt=12, space_before=6, space_after=4)
add_paragraph(doc, 'Student ID: 019101446',          size_pt=12, space_before=4, space_after=4)
add_paragraph(doc, 'Course: DATA236',                size_pt=12, space_before=4, space_after=4)
add_paragraph(doc, 'Assignment: Homework 8',         size_pt=12, space_before=4, space_after=10)

add_divider(doc)

add_body(doc, (
    'This document contains the implementation and screenshots for Homework 8, '
    'covering Part 1: Kafka-based User Management Service and '
    'Part 2: 3-Agent Mini-System with Kafka and LangChain.'
))

add_page_break(doc)


# ── PART 1 ────────────────────────────────────────────────
add_heading(doc, 'Part 1: Backend Service', size_pt=16)
add_divider(doc)

add_subheading(doc, 'Overview')
add_body(doc, (
    'A Kafka-based user management service was implemented using FastAPI and aiokafka. '
    'The service handles CREATE_USER and GET_USER operations through two Kafka topics: '
    'user_requests and user_responses. Every message includes a correlation_id, reply_to, '
    'and data field. Users are stored in-memory using a Python dictionary with UUID-generated IDs. '
    'Input validation covers email format and age > 0.'
))

add_subheading(doc, 'Screenshot 1 — Docker Containers Running')
add_image(doc, 'ss1.png',
          'Fig 1: docker ps output showing kafka, user-api, and user-worker containers running.')

add_subheading(doc, 'Screenshot 2a — Worker Service Started')
add_image(doc, 'ss2a.png',
          'Fig 2a: Worker container logs showing "Consumer is ready and listening..."')

add_subheading(doc, 'Screenshot 2b — FastAPI Service Running')
add_image(doc, 'ss2b.png',
          'Fig 2b: FastAPI service logs showing server started on http://0.0.0.0:8000.')

add_image(doc, 'ss2b1.png',
          'Fig 2b (continued): Additional FastAPI startup logs.')

add_subheading(doc, 'Screenshot 3 — CREATE_USER and GET_USER Operations')
add_image(doc, 'ss3.png',
          'Fig 3: homework_demo.py output showing successful CREATE_USER and GET_USER operations.')

add_subheading(doc, 'Screenshot 4 — Full Kafka Message Flow Logs')
add_image(doc, 'ss4a.png',
          'Fig 4a: Message sent to user_requests topic with correlation_id and reply_to fields.')
add_image(doc, 'ss4b.png',
          'Fig 4b: Worker received message from user_requests, processed it, and prepared response.')
add_image(doc, 'ss4c.png',
          'Fig 4c: Response sent to user_responses topic and returned by FastAPI to the client.')

add_page_break(doc)


# ── PART 2 ────────────────────────────────────────────────
add_heading(doc, 'Part 2: 3-Agent Mini-System with Kafka and LangChain', size_pt=16)
add_divider(doc)

add_subheading(doc, 'Overview')
add_body(doc, (
    'A 3-agent pipeline was built where all agents communicate exclusively through Kafka topics. '
    'No agent calls another directly. The Planner reads from the inbox topic and sends a structured '
    'TODO plan to tasks. The Writer reads from tasks and uses LangChain with a local Ollama '
    '(llama3) model to generate a short written answer, sending it to drafts. '
    'The Reviewer reads from drafts, evaluates the answer, and publishes the final result '
    'with "status": "approved" to the final topic.'
))

add_subheading(doc, 'System Workflow')
add_workflow_table(doc)

add_subheading(doc, 'Screenshot 5 — Kafka Running (Part 2)')
add_image(doc, 'ss-part2 - 1.png',
          'Fig 5: Kafka container (kafka-part2) running for Part 2.')

add_subheading(doc, 'Screenshot 6 — Topics Created')
add_image(doc, 'ss-part2-2.png',
          'Fig 6: All 4 topics listed — inbox, tasks, drafts, final.')

add_subheading(doc, 'Screenshot 7 — All 3 Agents Ready')
add_image(doc, 'ss-planner-running.png',
          'Fig 7a: Planner agent ready — listening on inbox topic.')
add_image(doc, 'ss-writer-running.png',
          'Fig 7b: Writer agent ready — listening on tasks topic.')
add_image(doc, 'ss-reviewer-running.png',
          'Fig 7c: Reviewer agent ready — listening on drafts topic.')

add_subheading(doc, 'Screenshot 8 — Question Sent (send_question.py)')
add_image(doc, 'ss-sender.png',
          'Fig 8: Terminal 4 showing question successfully sent to the inbox topic.')

add_subheading(doc, 'Screenshot 9 — Planner Agent Output')
add_image(doc, 'ss-planner.png',
          'Fig 9: Planner received question from inbox and sent TODO plan to tasks topic.')

add_subheading(doc, 'Screenshot 10 — Writer Agent Output (LangChain + Ollama)')
add_image(doc, 'ss-writer.png',
          'Fig 10: Writer received plan, called LangChain (Ollama/llama3), sent draft to drafts topic.')

add_subheading(doc, 'Screenshot 11 — Reviewer Approved (Final Message)')
add_image(doc, 'ss-reviewer.png',
          'Fig 11: Reviewer decision APPROVED — "status": "approved" and answer visible in final topic.')

add_page_break(doc)


# ── SHORT REPORT ──────────────────────────────────────────
add_heading(doc, 'How Kafka Helped the Agents Coordinate', size_pt=16)
add_divider(doc)

add_body(doc, (
    'Kafka acted as the central communication backbone for all agents in the system. '
    'Each agent is fully decoupled — the Planner, Writer, and Reviewer do not know '
    'about each other and never call one another directly. Instead, each agent simply '
    'reads from its input topic and writes to its output topic.'
))
add_body(doc, (
    'This decoupling means agents can run independently in separate processes or even '
    'separate machines, and each can be stopped and restarted without affecting the others. '
    'Kafka guarantees message delivery and ordering within a partition, so no message is '
    'lost even if an agent is temporarily unavailable.'
))
add_body(doc, (
    'The use of distinct topics (inbox, tasks, drafts, final) creates a clear and '
    'auditable pipeline where the flow of data can be monitored at every stage. '
    'This architecture scales easily — additional agents or processing steps can be '
    'added without modifying existing agents, simply by introducing new topics and consumers.'
))

# ── Save ──────────────────────────────────────────────────
doc.save(OUTPUT)
print(f'✅  Saved: {OUTPUT}')
